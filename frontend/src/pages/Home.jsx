import { Link } from 'react-router-dom';
import { ArrowRight, Camera, BarChart3, ShieldCheck } from 'lucide-react';

const Home = () => {
    return (
        <div className="flex flex-col">
            {/* Hero Section */}
            <section className="bg-gradient-to-br from-blue-50 to-white py-20 px-4">
                <div className="max-w-7xl mx-auto text-center">
                    <h1 className="text-5xl md:text-6xl font-extrabold text-gray-900 mb-6 leading-tight">
                        AI-Powered <span className="text-primary">Calorie Tracking</span> <br />
                        from a Single Photo
                    </h1>
                    <p className="text-xl text-gray-600 mb-10 max-w-2xl mx-auto">
                        Take a picture of your food and let our advanced AI estimate your calories, protein, and more.
                        Track your progress effortlessly.
                    </p>
                    <div className="flex flex-col sm:flex-row gap-4 justify-center">
                        <Link to="/upload" className="bg-primary text-white px-8 py-4 rounded-xl font-semibold text-lg hover:bg-blue-600 transition-all flex items-center justify-center gap-2 shadow-lg hover:shadow-xl">
                            Try It Now <ArrowRight size={20} />
                        </Link>
                        <Link to="/register" className="bg-white text-gray-700 border border-gray-200 px-8 py-4 rounded-xl font-semibold text-lg hover:bg-gray-50 transition-all flex items-center justify-center gap-2">
                            Sign Up Free
                        </Link>
                    </div>
                </div>
            </section>

            {/* Features */}
            <section className="py-20 px-4 bg-white">
                <div className="max-w-7xl mx-auto">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
                        <div className="text-center p-6 rounded-2xl bg-gray-50">
                            <div className="bg-blue-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6 text-primary">
                                <Camera size={32} />
                            </div>
                            <h3 className="text-2xl font-bold mb-4">Snap to Track</h3>
                            <p className="text-gray-600">Just take a photo of your meal. No more searching through massive databases.</p>
                        </div>
                        <div className="text-center p-6 rounded-2xl bg-gray-50">
                            <div className="bg-green-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6 text-secondary">
                                <BarChart3 size={32} />
                            </div>
                            <h3 className="text-2xl font-bold mb-4">Daily Insights</h3>
                            <p className="text-gray-600">Visualize your calorie intake and progress over time with intuitive charts.</p>
                        </div>
                        <div className="text-center p-6 rounded-2xl bg-gray-50">
                            <div className="bg-amber-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6 text-accent">
                                <ShieldCheck size={32} />
                            </div>
                            <h3 className="text-2xl font-bold mb-4">Science Backed</h3>
                            <p className="text-gray-600">Our AI uses models trained on thousands of dishes to provide accurate estimations.</p>
                        </div>
                    </div>
                </div>
            </section>
        </div>
    );
};

export default Home;
