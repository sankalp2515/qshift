QCC = qcc
QNX_VARIANT = gcc_ntox86_64

qts: qts.c
	$(QCC) -V$(QNX_VARIANT) $(CPPFLAGS) $(CFLAGS) $(LDFLAGS) -o $@ $< -l slog2

.PHONY: clean
clean:
	$(RM) qts
