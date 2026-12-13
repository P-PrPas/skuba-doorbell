# Source me: process-local user-space NVIDIA runtime (driver 580.95.05) for CUDA torch; read-only, not copied. See PLAN.md.
export LD_LIBRARY_PATH=/root/P/SKUBA/fast-bag/.runtime/nvidia-580.95.05/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
export NVSMI=/root/P/SKUBA/fast-bag/.runtime/nvidia-580.95.05/bin/nvidia-smi
export CUDA_DEVICE_ORDER=PCI_BUS_ID
