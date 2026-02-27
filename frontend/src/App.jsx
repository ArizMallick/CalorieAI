import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import AuthBootstrap from './components/AuthBootstrap';
import ProtectedRoute from './components/ProtectedRoute';
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import UploadMeal from './pages/UploadMeal';

function App() {
  return (
    <Router>
      <AuthBootstrap />
      <div className="min-h-screen bg-gray-50 flex flex-col">
        <Navbar />
        <main className="flex-grow">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route
              path="/dashboard"
              element={(
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              )}
            />
            <Route
              path="/upload"
              element={(
                <ProtectedRoute>
                  <UploadMeal />
                </ProtectedRoute>
              )}
            />
          </Routes>
        </main>
        <footer className="bg-white border-t border-gray-200 py-4 px-4 text-center text-sm text-gray-600">
          &copy; 2026 AI Powered Tools | Real-time Calorie Estimation | Authors: Ariz Hasan | Mohammed Mujtaba | Hussain Ammar
        </footer>
      </div>
    </Router>
  );
}

export default App;
