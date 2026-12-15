# Source me before GPU jobs.
# Needed only on machines whose container has no system libcuda: point NVIDIA_RUNTIME_DIR at a
# user-space NVIDIA driver runtime (a directory with lib/ and bin/nvidia-smi).
if [ -n "${NVIDIA_RUNTIME_DIR:-}" ]; then
  export LD_LIBRARY_PATH="$NVIDIA_RUNTIME_DIR/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  export NVSMI="$NVIDIA_RUNTIME_DIR/bin/nvidia-smi"
else
  export NVSMI="${NVSMI:-nvidia-smi}"
fi
export CUDA_DEVICE_ORDER=PCI_BUS_ID
