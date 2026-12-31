import sys

# La captura local usa soundcard con el loopback de Windows: en otro sistema (p. ej. dentro de
# Docker) ni siquiera se puede importar.
collect_ignore = [] if sys.platform == "win32" else ["test_local_source.py"]
