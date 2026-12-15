We are moving our QNX 8.0 startup from SLM to QPLMS. Below is our SLM config (the behaviour we must keep) and the QPLMS config an integrator wrote by hand. It boots fine.

Use the QShift tools to check on our QNX target whether recovery after restart(server) is unchanged. If it isn't, repair the QPLMS config with the smallest change that keeps the integrator's other choices, and verify again. Don't claim success unless qshift_verify returns equivalent=true. Finish with: the final verdict, the run ids, each line you changed and why (cite the SLM line), and the final config.

SLM config (slm.xml):
```xml
{{SLM}}
```

Hand-migrated QPLMS config:
```
{{CFG}}
```
