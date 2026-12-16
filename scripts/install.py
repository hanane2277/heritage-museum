# Prepares everything the app needs (called by start.bat / start.sh / start.command).
# First run: venv, packages (CUDA, CPU or macOS build of PyTorch), pretrained weights (SHA-256 checked).
# Later runs: only a quick check, no internet needed.

import hashlib
import os
import platform
import shutil
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READY_FILE = os.path.join(HERE, 'venv', 'heritage_ready.txt')
SYSTEM = platform.system()   # 'Windows', 'Darwin' (macOS) or 'Linux'
TORCH_VERSION = '2.11.0'
TORCHVISION_VERSION = '0.26.0'
OPTIONAL_PACKAGES = ['pyvirtualcam', 'ipykernel']   # only for the webcam-to-Zoom script and notebooks

WEIGHTS = [
    ('models/adain/vgg_normalised.pth',
     'https://github.com/naoto0804/pytorch-AdaIN/releases/download/v0.0.0/vgg_normalised.pth',
     '804ca2835ecf7539f0cd2a7ac3c18ce81e6f8468969ae7117ac0c148d286bb4a'),
    ('models/adain/decoder.pth',
     'https://github.com/naoto0804/pytorch-AdaIN/releases/download/v0.0.0/decoder.pth',
     '379ca41d59f3a37eed3599bbbc2560c19da5c458870a5ffd3a9dd41aa88f9472'),
    ('models/vgg19/vgg19-dcbb9e9d.pth',
     'https://download.pytorch.org/models/vgg19-dcbb9e9d.pth',
     'dcbb9e9dad569fff7a846263a77324fc34978fea2bfb039c012d710e1776ae44'),
    ('models/yolo/yolo26s-seg.pt',
     'https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26s-seg.pt',
     '3da1d83e31caec96f9300eb4064f4f62882c133c7c264d63dfe61a7c197837a4'),
    ('models/colorization/ddcolor_tiny_fp16.onnx',
     'https://huggingface.co/edgetools/ddcolor/resolve/main/ddcolor-tiny-fp16.onnx',
     '2653da00dc15e54a45e5200b61dbf82ee9ceaf56b02bb9b9657569ac775e82e6'),
    ('models/torch/hub/checkpoints/alexnet-owt-7be5be79.pth',
     'https://download.pytorch.org/models/alexnet-owt-7be5be79.pth',
     '7be5be791159472b1fbf3c69796f7cb30dca7ad8466c2df70058c37116cdee02'),
]


def step(text):
    print()
    print('=== ' + text + ' ===')


def stop(text):
    print()
    print('ERROR: ' + text)
    sys.exit(1)


def venv_python():
    if SYSTEM == 'Windows':
        return os.path.join(HERE, 'venv', 'Scripts', 'python.exe')
    return os.path.join(HERE, 'venv', 'bin', 'python')


def run(command):
    print('> ' + ' '.join(command))
    return subprocess.call(command) == 0


def has_nvidia_gpu():
    if shutil.which('nvidia-smi') is None:
        return False
    try:
        return subprocess.call(['nvidia-smi'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0
    except OSError:
        return False


def torch_install_command(python, system, nvidia):
    # which PyTorch build fits this computer
    if system == 'Darwin':
        # macOS: the normal PyPI build (Apple Silicon)
        return [python, '-m', 'pip', 'install',
                'torch==' + TORCH_VERSION, 'torchvision==' + TORCHVISION_VERSION]
    if nvidia:
        build = 'cu128'
    else:
        build = 'cpu'
    return [python, '-m', 'pip', 'install',
            'torch==' + TORCH_VERSION + '+' + build,
            'torchvision==' + TORCHVISION_VERSION + '+' + build,
            '--index-url', 'https://download.pytorch.org/whl/' + build,
            '--extra-index-url', 'https://pypi.org/simple']


def other_requirements():
    # requirements.txt without the torch lines, the CUDA index and the optional packages
    lines = []
    with open(os.path.join(HERE, 'requirements.txt')) as file:
        for line in file:
            line = line.strip()
            if line == '' or line.startswith('#') or line.startswith('--'):
                continue
            name = line.split('==')[0]
            if name in ['torch', 'torchvision'] or name in OPTIONAL_PACKAGES:
                continue
            lines.append(line)
    return lines


def optional_requirements():
    lines = []
    with open(os.path.join(HERE, 'requirements.txt')) as file:
        for line in file:
            line = line.strip()
            if line.split('==')[0] in OPTIONAL_PACKAGES:
                lines.append(line)
    return lines


def file_hash(path):
    sha = hashlib.sha256()
    with open(path, 'rb') as file:
        while True:
            block = file.read(1024 * 1024)
            if not block:
                break
            sha.update(block)
    return sha.hexdigest()


def download(url, path):
    part = path + '.part'
    try:
        with urllib.request.urlopen(url) as response, open(part, 'wb') as file:
            total = int(response.headers.get('Content-Length', 0))
            done = 0
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                file.write(block)
                done = done + len(block)
                if total > 0:
                    print('\r  %d / %d MB' % (done // 2**20, total // 2**20), end='', flush=True)
        print()
    except Exception as error:
        if os.path.exists(part):
            os.remove(part)
        stop('download failed: ' + url + ' (' + str(error) + ')')
    return part


def get_weights():
    for relative_path, url, expected in WEIGHTS:
        path = os.path.join(HERE, *relative_path.split('/'))
        if os.path.exists(path):
            if file_hash(path) == expected:
                print('OK (already there): ' + relative_path)
                continue
            print('Broken file, downloading again: ' + relative_path)
            os.remove(path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print('Downloading: ' + relative_path)
        part = download(url, path)
        if file_hash(part) != expected:
            os.remove(part)
            stop('the downloaded file is not correct (checksum): ' + relative_path + '. Run the setup again.')
        os.replace(part, path)
        print('OK: ' + relative_path)


def requirements_hash():
    with open(os.path.join(HERE, 'requirements.txt'), 'rb') as file:
        return hashlib.sha256(file.read()).hexdigest()


def weight_paths():
    return [os.path.join(HERE, *relative_path.split('/')) for relative_path, url, expected in WEIGHTS]


def already_ready():
    if not os.path.exists(venv_python()) or not os.path.exists(READY_FILE):
        return False
    with open(READY_FILE) as file:
        if file.read().strip() != requirements_hash():
            return False
    for path in weight_paths():
        if not os.path.exists(path):
            return False
    return True


def main():
    os.chdir(HERE)
    if already_ready():
        print('Environment is ready.')
        return
    print('First start: preparing the environment. This needs internet and takes a while (only once).')

    step('Step 1/5: Python')
    print('Python ' + platform.python_version() + ' on ' + SYSTEM + ' (' + platform.machine() + ')')
    if sys.version_info[:2] != (3, 12):
        stop('Python 3.12 is needed (this is ' + platform.python_version() + '). '
             'Get it from https://www.python.org/downloads/release/python-3128/')
    if SYSTEM == 'Darwin' and platform.machine() != 'arm64':
        stop('on macOS PyTorch ' + TORCH_VERSION + ' needs an Apple Silicon Mac (M1 or newer).')

    step('Step 2/5: virtual environment (venv)')
    python = venv_python()
    if os.path.exists(python):
        print('venv already exists, using it.')
    else:
        if not run([sys.executable, '-m', 'venv', 'venv']):
            stop('could not create the venv. On Ubuntu/Debian first run: sudo apt install python3.12-venv')
    if not run([python, '-m', 'pip', 'install', '--upgrade', 'pip', '--quiet']):
        stop('could not upgrade pip (check the internet connection).')

    step('Step 3/5: packages (the first time this downloads about 1-3 GB)')
    nvidia = has_nvidia_gpu()
    if SYSTEM == 'Darwin':
        print('macOS: installing the Apple build of PyTorch (runs on the CPU, slower than a GPU).')
    elif nvidia:
        print('NVIDIA GPU found: installing the CUDA build of PyTorch.')
    else:
        print('No NVIDIA GPU found: installing the CPU build of PyTorch (the app works, only slower).')
    if not run(torch_install_command(python, SYSTEM, nvidia)):
        stop('PyTorch install failed.')
    if not run([python, '-m', 'pip', 'install'] + other_requirements()):
        stop('package install failed.')
    if not run([python, '-m', 'pip', 'install'] + optional_requirements()):
        print('Note: optional packages (virtual camera for Zoom, notebooks) were not installed. The app does not need them.')

    step('Step 4/5: pretrained weights (about 1 GB, skipped if already there)')
    get_weights()

    step('Step 5/5: checking the installation')
    check = ("import torch, torchvision, cv2, gradio, ultralytics, onnxruntime, lpips, skimage; "
             "print('torch', torch.__version__, '| NVIDIA GPU:', torch.cuda.is_available())")
    if not run([python, '-c', check]):
        stop('some packages do not import.')

    with open(READY_FILE, 'w') as file:
        file.write(requirements_hash())
    print()
    print('Environment is ready.')


if __name__ == '__main__':
    main()
