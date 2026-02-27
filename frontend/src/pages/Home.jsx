import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Camera, BarChart3, ShieldCheck } from 'lucide-react';

const Home = () => {
    const heroImages = [
        'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=1400&q=80',
        'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=1400&q=80',
        'https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=1400&q=80',
        'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=1400&q=80',
    ];
    const [activeImage, setActiveImage] = useState(0);

    useEffect(() => {
        const timer = setInterval(() => {
            setActiveImage((prev) => (prev + 1) % heroImages.length);
        }, 3000);
        return () => clearInterval(timer);
    }, [heroImages.length]);

    return (
        <div className="flex flex-col">
            {/* Hero Section */}
            <section className="bg-gradient-to-br from-blue-50 to-white py-16 px-4">
                <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-10 items-center">
                    <div className="text-center lg:text-left lg:pl-10 xl:pl-16">
                        <h1 className="text-5xl md:text-6xl font-extrabold text-gray-900 mb-6 leading-tight">
                            AI-Powered <span className="text-primary">Calorie Tracking</span> <br />
                            from a Single Photo
                        </h1>
                        <p className="text-xl text-gray-600 mb-10 max-w-2xl mx-auto lg:mx-0">
                            Take a picture of your food and let our advanced AI estimate your calories, protein, and more.
                            Track your progress effortlessly.
                        </p>
                        <div className="flex flex-col sm:flex-row gap-4 justify-center lg:justify-start">
                            <Link to="/upload" className="bg-primary text-white px-8 py-4 rounded-xl font-semibold text-lg hover:bg-blue-600 transition-all flex items-center justify-center gap-2 shadow-lg hover:shadow-xl">
                                Try It Now <ArrowRight size={20} />
                            </Link>
                            <Link to="/register" className="bg-white text-gray-700 border border-gray-200 px-8 py-4 rounded-xl font-semibold text-lg hover:bg-gray-50 transition-all flex items-center justify-center gap-2">
                                Sign Up Free
                            </Link>
                        </div>
                    </div>

                    <div className="relative h-[280px] sm:h-[360px] lg:h-[430px] rounded-3xl overflow-hidden shadow-2xl border border-white/60">
                        {heroImages.map((image, index) => (
                            <img
                                key={image}
                                src={image}
                                alt="Delicious food"
                                className={`absolute inset-0 w-full h-full object-cover transition-opacity duration-700 ${index === activeImage ? 'opacity-100' : 'opacity-0'
                                    }`}
                                loading="lazy"
                            />
                        ))}
                        <div className="absolute inset-0 bg-gradient-to-t from-black/30 to-transparent" />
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
