import api from './api';

const PROFILE_PHOTO_MAX_BYTES = 9.5 * 1024 * 1024;
const PROFILE_PHOTO_MAX_DIMENSION = 1600;
const SUPPORTED_PROFILE_PHOTO_TYPES = new Set(['image/jpeg', 'image/png', 'image/webp']);

const blobToFile = (blob, originalFile) => {
    const baseName = originalFile.name?.replace(/\.[^.]+$/, '') || 'profil-fotografi';
    return new File([blob], `${baseName}.jpg`, {
        type: 'image/jpeg',
        lastModified: Date.now(),
    });
};

const loadImage = (file) => new Promise((resolve, reject) => {
    const imageUrl = URL.createObjectURL(file);
    const image = new Image();

    image.onload = () => {
        URL.revokeObjectURL(imageUrl);
        resolve(image);
    };
    image.onerror = () => {
        URL.revokeObjectURL(imageUrl);
        reject(new Error('Fotoğraf okunamadı. Lütfen JPG, PNG veya WEBP formatında başka bir görsel seç.'));
    };
    image.src = imageUrl;
});

const canvasToBlob = (canvas, quality) => new Promise((resolve) => {
    canvas.toBlob(resolve, 'image/jpeg', quality);
});

const prepareProfilePhotoFile = async (file) => {
    if (!SUPPORTED_PROFILE_PHOTO_TYPES.has(file.type)) {
        throw new Error('Profil fotoğrafı JPG, PNG veya WEBP formatında olmalı.');
    }

    if (file.size <= PROFILE_PHOTO_MAX_BYTES) {
        return file;
    }

    const image = await loadImage(file);
    const longestSide = Math.max(image.naturalWidth, image.naturalHeight);
    const scale = Math.min(1, PROFILE_PHOTO_MAX_DIMENSION / longestSide);
    const width = Math.max(1, Math.round(image.naturalWidth * scale));
    const height = Math.max(1, Math.round(image.naturalHeight * scale));

    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;

    const context = canvas.getContext('2d');
    context.fillStyle = '#ffffff';
    context.fillRect(0, 0, width, height);
    context.drawImage(image, 0, 0, width, height);

    for (const quality of [0.86, 0.78, 0.7, 0.62]) {
        const blob = await canvasToBlob(canvas, quality);
        if (!blob) continue;

        if (blob.size <= PROFILE_PHOTO_MAX_BYTES || quality === 0.62) {
            return blobToFile(blob, file);
        }
    }

    throw new Error('Profil fotoğrafı yükleme sınırını aşıyor. Lütfen daha küçük bir görsel seç.');
};

const userService = {
    getCurrentUser: async () => {
        const response = await api.get('/users/me');
        return response.data;
    },

    getPublicProfile: async (userId) => {
        const response = await api.get(`/users/${userId}/public`);
        return response.data;
    },

    updateProfile: async ({ firstName, lastName, department, grade, phoneNumber, bio }) => {
        const response = await api.patch('/users/me', {
            firstName,
            lastName,
            department,
            grade,
            phoneNumber,
            bio,
        });
        return response.data;
    },

    uploadProfilePhoto: async (file) => {
        const uploadFile = await prepareProfilePhotoFile(file);
        const formData = new FormData();
        formData.append('file', uploadFile);

        const response = await api.post('/users/me/photo', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    changePassword: async ({ currentPassword, newPassword }) => {
        const response = await api.post('/users/me/change-password', {
            currentPassword,
            newPassword,
        });
        return response.data;
    },

    /**
     * Kullanıcının onboarding tercihlerini kaydeder.
     * @param {string|null} preferredCategories - Virgülle ayrılmış kategori listesi (örn: "Elektronik,Kitap")
     * @param {string|null} preferredCondition  - Ürün durumu tercihi
     */
    updatePreferences: async ({ preferredCategories, preferredCondition }) => {
        const response = await api.patch('/users/preferences', {
            preferredCategories,
            preferredCondition,
        });
        return response.data;
    },
};

export default userService;
