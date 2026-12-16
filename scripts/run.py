# Starts the app (default) or another part of the project, using the venv.
# Usage: run.py [app|test|eval|webcam]

import os
import platform
import socket
import subprocess
import sys
import time
import webbrowser

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDRESS = 'http://127.0.0.1:7860'
TESTS = ['test_adain.py', 'test_evaluate.py', 'test_restore.py', 'test_colorize.py']


def venv_python():
    if platform.system() == 'Windows':
        return os.path.join(HERE, 'venv', 'Scripts', 'python.exe')
    return os.path.join(HERE, 'venv', 'bin', 'python')


def app_is_running():
    try:
        with socket.create_connection(('127.0.0.1', 7860), timeout=1):
            return True
    except OSError:
        return False


def start_app(python):
    if app_is_running():
        print('The app is already running: ' + ADDRESS)
        webbrowser.open(ADDRESS)
        return 0
    print('Starting the app... the browser opens at ' + ADDRESS + ' when it is ready.')
    print('Keep this window open while using the app. Close it to stop the app.')
    app = subprocess.Popen([python, os.path.join('src', 'app.py')], cwd=HERE)
    try:
        for second in range(300):
            if app.poll() is not None:
                print('The app stopped with an error (see the messages above).')
                return 1
            if app_is_running():
                webbrowser.open(ADDRESS)
                break
            time.sleep(1)
        return app.wait()
    except KeyboardInterrupt:
        app.terminate()
        return 0


def main():
    python = venv_python()
    mode = 'app'
    if len(sys.argv) > 1:
        mode = sys.argv[1]

    if mode == 'app':
        return start_app(python)
    if mode == 'test':
        for name in TESTS:
            print('\n=== ' + name + ' ===')
            subprocess.call([python, os.path.join('src', name)], cwd=HERE)
        return 0
    if mode == 'eval':
        subprocess.call([python, os.path.join('src', 'run_evaluation.py')], cwd=HERE)
        return subprocess.call([python, os.path.join('src', 'make_table.py')], cwd=HERE)
    if mode == 'webcam':
        return subprocess.call([python, os.path.join('src', 'webcam.py')], cwd=HERE)
    print('Usage: start [app|test|eval|webcam]')
    return 1


if __name__ == '__main__':
    sys.exit(main())
