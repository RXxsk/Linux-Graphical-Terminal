import argparse

def main():
    parser=argparse.ArgumentParser(prog="linux-hub")
    parser.add_argument("--version",action="store_true")
    args=parser.parse_args()
    if args.version:
        from . import __version__; print(__version__); return
    from .ui import LinuxHub
    LinuxHub().run()

if __name__=="__main__": main()
