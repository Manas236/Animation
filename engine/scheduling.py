"""Process-scoped locks and bounded renderer concurrency across dashboard jobs."""
import contextlib
import os
import time

@contextlib.contextmanager
def file_lock(path):
    handle=path.open('a+b')
    try:
        if os.name=='nt':
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
    finally: handle.close()

@contextlib.contextmanager
def capacity(root,cancelled):
    slots=max(1,min(4,int(os.getenv('STUDIO_WORKERS','2'))))
    with contextlib.ExitStack() as stack:
        while True:
            if cancelled(): raise InterruptedError('Cancelled by user')
            for i in range(slots):
                try: stack.enter_context(file_lock(root/f'worker-{i}.lock'))
                except (BlockingIOError,PermissionError): continue
                yield
                return
            time.sleep(.25)
