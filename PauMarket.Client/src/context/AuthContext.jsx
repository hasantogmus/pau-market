import React, { createContext, useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { jwtDecode } from "jwt-decode";
import api from '../services/api';

export const AuthContext = createContext();

const USER_PROFILE_CACHE_KEY = 'paumarket_user_profile';

const getFullNameFromToken = (decodedToken) => {
    let fullName = decodedToken.name || decodedToken.unique_name || decodedToken['http://schemas.xmlsoap.org/ws/2005/05/identity/claims/name'];
    if (!fullName && decodedToken.given_name) {
        fullName = decodedToken.family_name
            ? `${decodedToken.given_name} ${decodedToken.family_name}`
            : decodedToken.given_name;
    }
    return fullName || 'Kullanıcı';
};

const getBaseUserFromToken = (decodedToken) => ({
    id: Number(decodedToken.nameid || decodedToken.sub || decodedToken['http://schemas.xmlsoap.org/ws/2005/05/identity/claims/nameidentifier']),
    email: decodedToken.email || decodedToken['http://schemas.xmlsoap.org/ws/2005/05/identity/claims/emailaddress'],
    name: getFullNameFromToken(decodedToken),
    role: decodedToken.role || decodedToken['http://schemas.microsoft.com/ws/2008/06/identity/claims/role'],
});

const readCachedUserProfile = (baseUser) => {
    try {
        const rawProfile = localStorage.getItem(USER_PROFILE_CACHE_KEY);
        if (!rawProfile) return {};

        const cachedProfile = JSON.parse(rawProfile);
        const sameId = Number(cachedProfile.id) === Number(baseUser.id);
        const sameEmail = cachedProfile.email?.toLowerCase?.() === baseUser.email?.toLowerCase?.();

        if (!sameId && !sameEmail) return {};

        return {
            ...(cachedProfile.name ? { name: cachedProfile.name } : {}),
            ...(cachedProfile.profilePhotoUrl ? { profilePhotoUrl: cachedProfile.profilePhotoUrl } : {}),
        };
    } catch {
        localStorage.removeItem(USER_PROFILE_CACHE_KEY);
        return {};
    }
};

const parseUserFromToken = (decodedToken) => {
    const baseUser = getBaseUserFromToken(decodedToken);
    return {
        ...baseUser,
        ...readCachedUserProfile(baseUser),
    };
};

const cacheUserProfile = (user) => {
    if (!user) return;

    localStorage.setItem(USER_PROFILE_CACHE_KEY, JSON.stringify({
        id: user.id,
        email: user.email,
        name: user.name,
        profilePhotoUrl: user.profilePhotoUrl || '',
    }));
};

const mergeProfileIntoUser = (baseUser, profile) => {
    const fullName = `${profile.firstName || ''} ${profile.lastName || ''}`.trim();
    return {
        ...baseUser,
        ...(fullName ? { name: fullName } : {}),
        ...(profile.profilePhotoUrl ? { profilePhotoUrl: profile.profilePhotoUrl } : {}),
    };
};

const getInitialAuthState = () => {
    const token = localStorage.getItem('token');

    if (!token) {
        return { user: null, isAuthenticated: false };
    }

    try {
        const decodedToken = jwtDecode(token);

        if (decodedToken.exp * 1000 < Date.now()) {
            localStorage.removeItem('token');
            return { user: null, isAuthenticated: false };
        }

        return {
            user: parseUserFromToken(decodedToken),
            isAuthenticated: true
        };
    } catch (error) {
        console.error("Token decode hatası:", error);
        localStorage.removeItem('token');
        return { user: null, isAuthenticated: false };
    }
};

export const AuthProvider = ({ children }) => {
    const initialAuthState = getInitialAuthState();

    const [user, setUser] = useState(initialAuthState.user);
    const [isAuthenticated, setIsAuthenticated] = useState(initialAuthState.isAuthenticated);
    const [isLoading] = useState(false);
    const navigate = useNavigate();

    const logout = useCallback(() => {
        localStorage.removeItem('token');
        setUser(null);
        setIsAuthenticated(false);
        navigate('/');
    }, [navigate]);

    const login = (token, redirectPath = '/') => {
        localStorage.setItem('token', token);
        const decodedToken = jwtDecode(token);
        const parsedUser = parseUserFromToken(decodedToken);
        setUser(parsedUser);
        cacheUserProfile(parsedUser);
        setIsAuthenticated(true);
        if (redirectPath) {
            navigate(redirectPath);
        }
    };

    const updateUser = useCallback((updates) => {
        setUser((prev) => {
            if (!prev) return prev;

            const nextUser = { ...prev, ...updates };
            cacheUserProfile(nextUser);
            return nextUser;
        });
    }, []);

    useEffect(() => {
        if (!isAuthenticated || !user?.id) return;

        let ignore = false;

        const hydrateUserProfile = async () => {
            try {
                const response = await api.get('/users/me');
                if (ignore) return;

                setUser((prev) => {
                    if (!prev) return prev;

                    const nextUser = mergeProfileIntoUser(prev, response.data);
                    cacheUserProfile(nextUser);
                    return nextUser;
                });
            } catch {
                // Profil fotoğrafı navbar için yardımcı veridir; hata ana auth akışını bozmamalı.
            }
        };

        hydrateUserProfile();

        return () => {
            ignore = true;
        };
    }, [isAuthenticated, user?.id]);

    useEffect(() => {
        const handleAuthExpired = () => {
            logout();
        };

        window.addEventListener('auth-expired', handleAuthExpired);
        return () => window.removeEventListener('auth-expired', handleAuthExpired);
    }, [logout]);

    return (
        <AuthContext.Provider value={{ user, isAuthenticated, isLoading, login, logout, updateUser }}>
            {!isLoading && children}
        </AuthContext.Provider>
    );
};
