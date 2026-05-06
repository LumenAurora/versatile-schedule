import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts';

interface CompletionRate {
  average: number;
  data: Array<{ date: string; rate: number }>;
}

interface CategoryDist {
  name: string;
  count: number;
  percentage: number;
  color: string;
}

const COLORS = ['#6366f1', '#8b5cf6', '#f43f5e', '#10b981', '#f59e0b', '#3b82f6'];

const Analytics = () => {
  const [completionRate, setCompletionRate] = useState<CompletionRate | null>(null);
  const [categoryDist, setCategoryDist] = useState<CategoryDist[]>([]);
  const [heatmapData, setHeatmapData] = useState<Array<{ date: string; count: number }>>([]);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      // Fetch completion rate
      const rateRes = await fetch('/api/v1/analytics/completion-rate?period=month');
      const rateData = await rateRes.json();
      setCompletionRate(rateData);

      // Fetch category distribution
      const catRes = await fetch('/api/v1/analytics/category-distribution?period=month');
      const catData = await catRes.json();
      setCategoryDist(catData);

      // Fetch heatmap data
      const heatmapRes = await fetch('/api/v1/analytics/heatmap');
      const heatmapData = await heatmapRes.json();
      setHeatmapData(heatmapData);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-800">统计分析</h2>

      {/* Completion Rate Chart */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h3 className="text-lg font-semibold mb-4">任务完成率趋势</h3>
        {completionRate && (
          <>
            <div className="mb-4">
              <span className="text-3xl font-bold text-primary">
                {completionRate.average.toFixed(1)}%
              </span>
              <span className="text-gray-500 ml-2">平均完成率</span>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={completionRate.data.slice(-14)}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="rate" fill="#6366f1" name="完成率(%)" />
              </BarChart>
            </ResponsiveContainer>
          </>
        )}
      </div>

      {/* Category Distribution */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h3 className="text-lg font-semibold mb-4">分类分布</h3>
        {categoryDist.length > 0 ? (
          <div className="flex items-center justify-center">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={categoryDist}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percentage }) => `${name} ${percentage.toFixed(0)}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="count"
                >
                  {categoryDist.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="text-center text-gray-500 py-8">暂无数据</p>
        )}
      </div>

      {/* Heatmap */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h3 className="text-lg font-semibold mb-4">任务完成热力图</h3>
        {heatmapData.length > 0 ? (
          <div className="grid grid-cols-7 gap-2">
            {heatmapData.slice(-28).map((item, index) => {
              const intensity = Math.min(item.count / 5, 1);
              return (
                <div
                  key={index}
                  className={`aspect-square rounded flex items-center justify-center text-xs ${
                    item.count === 0
                      ? 'bg-gray-100'
                      : `bg-green-${Math.max(200, 500 - Math.floor(intensity * 300))}`
                  }`}
                  title={`${item.date}: ${item.count} 个任务`}
                >
                  {item.count > 0 && item.count}
                </div>
              );
            })}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-8">暂无数据</p>
        )}
      </div>
    </div>
  );
};

export default Analytics;
