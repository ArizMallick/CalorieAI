import { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Utensils, Flame, TrendingUp, Calendar } from 'lucide-react';
import api from '../lib/api';
import { extractApiError } from '../lib/errors';

const Dashboard = () => {
    const [activeDays, setActiveDays] = useState('Weekly');
    const [summary, setSummary] = useState({ total_calories: 0, meal_count: 0 });
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchSummary = async () => {
            try {
                const response = await api.get('/summary/me');
                setSummary(response.data);
            } catch (error) {
                console.error('Failed to fetch summary:', error);
                setError(extractApiError(error, 'Failed to load dashboard summary'));
            } finally {
                setLoading(false);
            }
        };
        fetchSummary();
    }, []);

    const data = [
        { name: 'Today', calories: summary.total_calories },
        // Mocking other days for visual purposes since we only have a simple aggregate
        { name: 'Mon', calories: 1850 },
        { name: 'Tue', calories: 2100 },
        { name: 'Wed', calories: 1950 },
        { name: 'Thu', calories: 2300 },
        { name: 'Fri', calories: 1800 },
        { name: 'Sat', calories: 2500 },
    ];

    return (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-10 gap-4">
                <div>
                    <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
                    <p className="text-gray-600">Track your progress and insights.</p>
                </div>
                <div className="flex bg-gray-100 p-1 rounded-xl">
                    {['Daily', 'Weekly', 'Monthly'].map((tab) => (
                        <button
                            key={tab}
                            onClick={() => setActiveDays(tab)}
                            className={`px-4 py-2 rounded-lg text-sm font-semibold transition-all ${activeDays === tab ? 'bg-white text-primary shadow-sm' : 'text-gray-500 hover:text-gray-900'
                                }`}
                        >
                            {tab}
                        </button>
                    ))}
                </div>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-10">
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center gap-4">
                    <div className="bg-blue-100 p-3 rounded-xl text-primary">
                        <Flame size={24} />
                    </div>
                    <div>
                        <p className="text-sm text-gray-500">Total Calories</p>
                        <p className="text-2xl font-bold text-gray-900">{loading ? '...' : summary.total_calories}</p>
                    </div>
                </div>
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center gap-4">
                    <div className="bg-green-100 p-3 rounded-xl text-secondary">
                        <Utensils size={24} />
                    </div>
                    <div>
                        <p className="text-sm text-gray-500">Total Meals</p>
                        <p className="text-2xl font-bold text-gray-900">{loading ? '...' : summary.meal_count}</p>
                    </div>
                </div>
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center gap-4">
                    <div className="bg-purple-100 p-3 rounded-xl text-purple-600">
                        <TrendingUp size={24} />
                    </div>
                    <div>
                        <p className="text-sm text-gray-500">Goal Met</p>
                        <p className="text-2xl font-bold text-gray-900">85%</p>
                    </div>
                </div>
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center gap-4">
                    <div className="bg-orange-100 p-3 rounded-xl text-accent">
                        <Calendar size={24} />
                    </div>
                    <div>
                        <p className="text-sm text-gray-500">Streak</p>
                        <p className="text-2xl font-bold text-gray-900">12 Days</p>
                    </div>
                </div>
            </div>

            {/* Chart Section */}
            <div className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100 mb-10">
                {error && (
                    <div className="mb-6 bg-red-50 text-red-600 p-4 rounded-xl text-sm font-medium border border-red-100">
                        {error}
                    </div>
                )}
                <h3 className="text-xl font-bold text-gray-900 mb-6">Calorie Consumption</h3>
                <div className="h-[400px] w-full">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={data}>
                            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f3f4f6" />
                            <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#9ca3af' }} dy={10} />
                            <YAxis axisLine={false} tickLine={false} tick={{ fill: '#9ca3af' }} />
                            <Tooltip
                                cursor={{ fill: '#f9fafb' }}
                                contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                            />
                            <Bar dataKey="calories" radius={[6, 6, 0, 0]} barSize={40}>
                                {data.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={entry.calories > 2200 ? '#f59e0b' : '#3b82f6'} />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
