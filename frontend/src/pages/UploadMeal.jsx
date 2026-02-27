import { useState } from 'react';
import { Upload, Trash2, CheckCircle2, Loader2, Sparkles } from 'lucide-react';
import api from '../lib/api';
import { extractApiError } from '../lib/errors';

const UploadMeal = () => {
    const [image, setImage] = useState(null);
    const [imageFile, setImageFile] = useState(null);
    const [prediction, setPrediction] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleImageChange = (e) => {
        const file = e.target.files[0];
        if (file) {
            setImage(URL.createObjectURL(file));
            setImageFile(file);
            // Reset prediction when new image is uploaded
            setPrediction(null);
            setError('');
        }
    };

    const handlePredict = async () => {
        if (!imageFile) return;

        setLoading(true);
        setError('');
        const formData = new FormData();
        formData.append('file', imageFile);

        try {
            const response = await api.post('/estimate-and-log', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });

            const estimation = response.data;
            setPrediction({
                food_name: estimation.food_name,
                calories: estimation.calories,
                protein: estimation.protein || "N/A",
                carbs: estimation.carbs || "N/A",
                fats: estimation.fats || "N/A",
                accuracy: "AI Estimated"
            });
        } catch (error) {
            console.error('Prediction failed:', error);
            setError(extractApiError(error, 'Failed to get estimation from server.'));
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-3xl mx-auto px-4 py-12">
            <div className="text-center mb-10">
                <h1 className="text-4xl font-bold text-gray-900 mb-4">Meal Estimator</h1>
                <p className="text-gray-600">Upload a photo of your meal and let the AI do the magic.</p>
            </div>

            <div className="bg-white rounded-3xl shadow-xl border border-gray-100 overflow-hidden">
                <div className="p-8">
                    {!image ? (
                        <div className="border-2 border-dashed border-gray-200 rounded-2xl p-12 text-center hover:border-primary transition-colors group cursor-pointer relative">
                            <input
                                type="file"
                                onChange={handleImageChange}
                                className="absolute inset-0 opacity-0 cursor-pointer"
                                accept="image/*"
                            />
                            <div className="bg-blue-50 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform">
                                <Upload className="text-primary" size={32} />
                            </div>
                            <h3 className="text-xl font-semibold mb-2">Click to Upload</h3>
                            <p className="text-gray-500">or drag and drop your meal photo</p>
                        </div>
                    ) : (
                        <div className="space-y-6">
                            <div className="relative rounded-2xl overflow-hidden aspect-video bg-gray-100">
                                <img src={image} alt="Meal" className="w-full h-full object-cover" />
                                <button
                                    onClick={() => setImage(null)}
                                    className="absolute top-4 right-4 bg-white/80 backdrop-blur-md p-2 rounded-full text-red-500 hover:bg-white transition-colors"
                                >
                                    <Trash2 size={20} />
                                </button>
                            </div>

                            {!prediction && (
                                <button
                                    onClick={handlePredict}
                                    disabled={loading}
                                    className="w-full bg-primary text-white py-4 rounded-xl font-bold text-lg hover:bg-blue-600 transition-all flex items-center justify-center gap-2 shadow-lg disabled:opacity-70"
                                >
                                    {loading ? (
                                        <>
                                            <Loader2 className="animate-spin" size={24} /> Analyzing Meal...
                                        </>
                                    ) : (
                                        <>
                                            <Sparkles size={24} /> Get AI Estimation
                                        </>
                                    )}
                                </button>
                            )}
                        </div>
                    )}

                    {prediction && (
                        <div className="mt-8 pt-8 border-t border-gray-100 animate-in fade-in slide-in-from-bottom-4 duration-500">
                            <div className="flex items-center gap-3 mb-6">
                                <CheckCircle2 className="text-secondary" size={28} />
                                <h3 className="text-2xl font-bold text-gray-900">Estimation Results</h3>
                            </div>

                            <div className="grid grid-cols-2 gap-4 mb-8">
                                <div className="bg-gray-50 p-4 rounded-2xl border border-gray-100">
                                    <p className="text-sm text-gray-500 mb-1">Estimated Dish</p>
                                    <p className="text-lg font-bold text-gray-900">{prediction.food_name}</p>
                                </div>
                                <div className="bg-blue-50 p-4 rounded-2xl border border-blue-100">
                                    <p className="text-sm text-primary mb-1">Total Calories</p>
                                    <p className="text-2xl font-extrabold text-primary">{prediction.calories} kcal</p>
                                </div>
                            </div>

                            <div className="grid grid-cols-3 gap-4">
                                <div className="text-center p-3 rounded-xl bg-orange-50 border border-orange-100">
                                    <p className="text-xs text-orange-600 mb-1 uppercase font-bold">Protein</p>
                                    <p className="font-bold text-gray-900">{prediction.protein}</p>
                                </div>
                                <div className="text-center p-3 rounded-xl bg-green-50 border border-green-100">
                                    <p className="text-xs text-green-600 mb-1 uppercase font-bold">Carbs</p>
                                    <p className="font-bold text-gray-900">{prediction.carbs}</p>
                                </div>
                                <div className="text-center p-3 rounded-xl bg-blue-50 border border-blue-100">
                                    <p className="text-xs text-blue-600 mb-1 uppercase font-bold">Fats</p>
                                    <p className="font-bold text-gray-900">{prediction.fats}</p>
                                </div>
                            </div>

                            <div className="mt-8 flex gap-4">
                                <button className="flex-1 bg-secondary text-white py-3 rounded-xl font-bold hover:opacity-90 transition-all">
                                    Meal Logged
                                </button>
                                <button className="flex-1 bg-white text-gray-700 border border-gray-200 py-3 rounded-xl font-bold hover:bg-gray-50 transition-all">
                                    Edit Details
                                </button>
                            </div>
                        </div>
                    )}

                    {error && (
                        <div className="mt-6 bg-red-50 text-red-600 p-4 rounded-xl text-sm font-medium border border-red-100">
                            {error}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default UploadMeal;
