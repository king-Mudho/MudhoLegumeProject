import { useState, useEffect } from 'react';
import { Camera, CameraResultType, CameraSource } from '@capacitor/camera';

export function usePhotoGallery() {
  const takePhoto = async () => {
    try {
      const cameraPhoto = await Camera.getPhoto({
        resultType: CameraResultType.Uri,
        source: CameraSource.Camera,
        quality: 100 // Adjust quality as needed
      });

      console.log(cameraPhoto)

      return {
        filepath: cameraPhoto.path || '',
        webviewPath: cameraPhoto.webPath
      };
    } catch (e) {
      console.error(e);
      return null;
    }
  };

  return {
    takePhoto
  };
}
