#!/bin/zsh
# Camera tracking with COLMAP for one folder holding images/ (CPU only).
# usage: tools/sfm.sh <video_dir>
set -e
D=$1
rm -rf $D/db.db $D/sparse; mkdir -p $D/sparse $D/txt
colmap feature_extractor --database_path $D/db.db --image_path $D/images \
  --ImageReader.single_camera 1 --ImageReader.camera_model SIMPLE_RADIAL \
  --FeatureExtraction.use_gpu 0 --SiftExtraction.max_num_features 8000 \
  --SiftExtraction.estimate_affine_shape 1 --SiftExtraction.domain_size_pooling 1 >/dev/null
colmap exhaustive_matcher --database_path $D/db.db --FeatureMatching.use_gpu 0 --SiftMatching.cpu_brute_force_matcher 1 >/dev/null
colmap mapper --database_path $D/db.db --image_path $D/images --output_path $D/sparse >/dev/null 2>&1
best=$(for m in $D/sparse/*; do echo "$(colmap model_analyzer --path $m 2>&1 | grep -i 'Registered images' | grep -o '[0-9]*$') $m"; done | sort -n | tail -1)
echo "best model: $best"
colmap model_converter --input_path ${best#* } --output_path $D/txt --output_type TXT
colmap model_analyzer --path ${best#* } 2>&1 | grep -iE "images|points|reprojection"
