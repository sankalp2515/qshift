#include <errno.h>
#include <fcntl.h>
#include <spawn.h>
#include <stdio.h>
#include <string.h>
#include <sys/slog2.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

extern char **environ;

static int stamp(FILE *output)
{
    struct timespec now;

    if (clock_gettime(CLOCK_MONOTONIC, &now) != 0)
        return -1;
    return fprintf(output, "%lld.%03ld\n",
                   (long long)now.tv_sec * 1000 + now.tv_nsec / 1000000,
                   now.tv_nsec / 1000 % 1000);
}

static int dump_probe_log(FILE *log, char *buffer_name)
{
    char *args[] = {"slog2info", "-b", buffer_name, NULL};
    posix_spawn_file_actions_t actions;
    int error = posix_spawn_file_actions_init(&actions);
    if (error == 0) {
        pid_t child;
        error = posix_spawn_file_actions_adddup2(&actions, fileno(log), STDOUT_FILENO);
        if (error == 0)
            error = posix_spawnp(&child, args[0], &actions, NULL, args, environ);
        posix_spawn_file_actions_destroy(&actions);
        if (error == 0) {
            int status;
            while (waitpid(child, &status, 0) < 0) {
                if (errno != EINTR)
                    return -1;
            }
            if (WIFEXITED(status) && WEXITSTATUS(status) == 0)
                return 0;
            error = EIO;
        }
    }
    errno = error;
    return -1;
}

static int record(FILE *trace, FILE *log, const char *kind,
                  const char *component, const char *pid)
{
    char buffer_name[64];
    snprintf(buffer_name, sizeof(buffer_name), "qshift_probe_%ld", (long)getpid());
    slog2_buffer_set_config_t config = {
        .num_buffers = 1,
        .buffer_set_name = buffer_name,
        .verbosity_level = SLOG2_INFO,
        .buffer_config = {{.buffer_name = "events", .num_pages = 1}},
    };
    slog2_buffer_t buffer;

    /* Dump this invocation's native log while its buffer is still active.
       Exited processes' buffers can be evicted before the run finishes. */
    if (slog2_register(&config, &buffer, SLOG2_ALLOC_TYPE_SHMEM) < 0 ||
        slog2f(buffer, 0, SLOG2_INFO, "QSHIFT_PROBE %s %s %s", kind, component, pid) < 0 ||
        dump_probe_log(log, buffer_name) < 0)
        perror("qts: native slog2 record");

    if (fprintf(trace, "%s\t%s\t%s\t", kind, component, pid) < 0)
        return -1;
    return stamp(trace);
}

static int snapshot(FILE *input, const char *path)
{
    char buffer[4096];
    size_t count;
    FILE *output = fopen(path, "w");
    if (output == NULL)
        return -1;

    rewind(input);
    while ((count = fread(buffer, 1, sizeof(buffer), input)) != 0) {
        if (fwrite(buffer, 1, count, output) != count)
            break;
    }
    int failed = count != 0 || ferror(input);
    if (fclose(output) != 0)
        failed = 1;
    return failed ? -1 : 0;
}

int main(int argc, char *argv[])
{
    if (argc == 1)
        return stamp(stdout) < 0;
    int capturing = argc == 6 && strcmp(argv[1], "snapshot") == 0;
    if (!capturing && (argc != 7 || strcmp(argv[1], "record") != 0))
        return 1;

    FILE *trace = fopen(argv[2], "a+");
    if (trace == NULL) {
        perror(argv[2]);
        return 1;
    }
    /* Serialize both outputs and snapshot them under the same lock. */
    struct flock lock = {.l_type = F_WRLCK, .l_whence = SEEK_SET};
    if (fcntl(fileno(trace), F_SETLKW, &lock) == -1) {
        perror("qts: trace lock");
        fclose(trace);
        return 1;
    }

    int failed = 0;
    FILE *log = fopen(argv[3], "a+");
    if (log == NULL) {
        failed = 1;
    } else {
        if (capturing)
            failed = snapshot(trace, argv[4]) < 0 || snapshot(log, argv[5]) < 0;
        else
            failed = record(trace, log, argv[4], argv[5], argv[6]) < 0;
        if (fclose(log) != 0)
            failed = 1;
    }
    if (fclose(trace) != 0)
        failed = 1;
    if (failed)
        perror("qts");
    return failed;
}
