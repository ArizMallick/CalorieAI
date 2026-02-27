import { Link, useNavigate } from 'react-router-dom';
import { ChefHat, LayoutDashboard, LogIn, LogOut, Upload, UserPlus } from 'lucide-react';
import { clearAuth, isAuthenticated } from '../lib/auth';

const Navbar = () => {
    const navigate = useNavigate();
    const authenticated = isAuthenticated();

    const handleLogout = () => {
        clearAuth();
        navigate('/login');
    };

    return (
        <nav className="bg-white shadow-sm border-b">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between h-16">
                    <div className="flex items-center">
                        <Link to="/" className="flex items-center gap-2 text-primary font-bold text-xl">
                            <ChefHat className="w-8 h-8" />
                            <span>CalorieAI</span>
                        </Link>
                    </div>
                    <div className="flex items-center gap-6">
                        <Link to="/dashboard" className="flex items-center gap-1 text-gray-600 hover:text-primary transition-colors">
                            <LayoutDashboard size={18} />
                            <span>Dashboard</span>
                        </Link>
                        <Link to="/upload" className="flex items-center gap-1 text-gray-600 hover:text-primary transition-colors">
                            <Upload size={18} />
                            <span>Estimate</span>
                        </Link>
                        {authenticated ? (
                            <button
                                onClick={handleLogout}
                                className="flex items-center gap-1 bg-primary text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors"
                            >
                                <LogOut size={18} />
                                <span>Logout</span>
                            </button>
                        ) : (
                            <>
                                <Link to="/register" className="flex items-center gap-1 text-gray-600 hover:text-primary transition-colors">
                                    <UserPlus size={18} />
                                    <span>Register</span>
                                </Link>
                                <Link to="/login" className="flex items-center gap-1 bg-primary text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors">
                                    <LogIn size={18} />
                                    <span>Login</span>
                                </Link>
                            </>
                        )}
                    </div>
                </div>
            </div>
        </nav>
    );
};

export default Navbar;
