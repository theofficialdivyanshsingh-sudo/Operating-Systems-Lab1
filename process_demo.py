"""Part A: system calls, process creation and observation (Linux/WSL2)."""
import os, sys, subprocess

def main():
    print(f"[Parent] PID={os.getpid()} PPID={os.getppid()} UID={os.getuid()}")
    try:
        pid = os.fork()                      # fork() system call
    except OSError as e:
        sys.exit(f"fork failed: {e}")
    if pid == 0:
        print(f"[Child ] PID={os.getpid()} PPID={os.getppid()}")
        try:
            os.execvp("ls", ["ls", "-l", "/proc/self/status"])   # exec() replaces image
        except OSError as e:
            print("exec failed:", e); os._exit(1)
    else:
        _, status = os.waitpid(pid, 0)       # wait() system call
        print(f"[Parent] child {pid} exited, code={os.WEXITSTATUS(status)}")

    # Observe processes with approved Linux commands
    print("\n--- ps -o pid,ppid,stat,cmd (first 8 lines) ---")
    out = subprocess.run(["ps", "-o", "pid,ppid,stat,cmd", "-e"],
                         capture_output=True, text=True, check=False).stdout
    print("\n".join(out.splitlines()[:8]))

    # Zombie demonstration: child exits, parent has not yet waited
    z = os.fork()
    if z == 0:
        os._exit(0)
    import time; time.sleep(0.5)
    st = subprocess.run(["ps", "-o", "pid,stat,cmd", "-p", str(z)],
                        capture_output=True, text=True).stdout
    print("\n--- zombie (STAT=Z) before wait() ---\n" + st)
    os.waitpid(z, 0)

if __name__ == "__main__":
    main()
