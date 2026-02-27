import { useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import api from '../lib/api';
import { clearAuth, isAuthenticated } from '../lib/auth';

const AuthBootstrap = () => {
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const validateToken = async () => {
      if (!isAuthenticated()) return;
      try {
        const response = await api.get('/me');
        localStorage.setItem('user_id', response.data.id);
        localStorage.setItem('user_email', response.data.email);
      } catch {
        clearAuth();
        if (location.pathname === '/dashboard' || location.pathname === '/upload') {
          navigate('/login', { replace: true });
        }
      }
    };

    validateToken();
  }, [location.pathname, navigate]);

  return null;
};

export default AuthBootstrap;
