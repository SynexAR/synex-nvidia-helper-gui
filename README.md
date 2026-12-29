# synex-nvidia-helper-gui

Graphical tool to install and configure NVIDIA drivers on Synex (Debian 13).

## Features

- Configures NVIDIA's official CUDA repository for Debian 13 through `cuda-keyring`
- Detects the GPU with `nvidia-driver-assistant` and suggests the proper driver
- Legacy mode for older driver branches, using NVIDIA's official `.run` installers
- Guides the installation and offers to reboot to activate the driver

Technical details of each run are logged to `/tmp/nvidia-install.log`.

## Build

    ./build.sh

## License

GPL-3.0-or-later. See `LICENSE`.
