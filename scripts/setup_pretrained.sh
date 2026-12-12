#!/usr/bin/env bash
# Fetch third-party pretrained assets into data/pretrained (gitignored). Needs: uv pip install torch torchaudio (cpu) tensorflow-cpu tf_keras h5py torchlibrosa
set -e
cd "$(dirname "$0")/.."; mkdir -p data/pretrained/yamnet; cd data/pretrained
for f in yamnet.py features.py params.py yamnet_class_map.csv; do
  curl -sL -o yamnet/$f https://raw.githubusercontent.com/tensorflow/models/master/research/audioset/yamnet/$f; done
curl -sL -o yamnet/yamnet.h5 https://storage.googleapis.com/audioset/yamnet.h5
curl -sL -o "Cnn14_16k_mAP=0.438.pth" "https://zenodo.org/records/3987831/files/Cnn14_16k_mAP%3D0.438.pth?download=1"
curl -sL -o panns_class_labels_indices.csv http://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/class_labels_indices.csv
[ -d EfficientAT ] || git clone --depth 1 https://github.com/fschmid56/EfficientAT.git   # tested at a425fdc
