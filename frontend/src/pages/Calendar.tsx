import { useEffect, useState } from 'react';
import { format, startOfMonth, endOfMonth, eachDayOfInterval, isSameMonth, isToday } from 'date-fns';
import { zhCN } from 'date-fns/locale';

interface CalendarDay {
  date: Date;
  tasks: any[];
}

const Calendar = () => {
  const [currentDate, setCurrentDate] = useState(new Date());
  const [calendarDays, setCalendarDays] = useState<CalendarDay[]>([]);

  useEffect(() => {
    generateCalendar();
  }, [currentDate]);

  const generateCalendar = async () => {
    const start = startOfMonth(currentDate);
    const end = endOfMonth(currentDate);
    const days = eachDayOfInterval({ start, end });

    // Fetch tasks for this month
    const year = currentDate.getFullYear();
    const month = currentDate.getMonth() + 1;

    try {
      const res = await fetch(`/api/v1/calendar/month?year=${year}&month=${month}`);
      const data = await res.json();

      const daysWithTasks = days.map((day) => {
        const dateStr = format(day, 'yyyy-MM-dd');
        const dayData = data.days.find((d: any) => d.date === dateStr);
        return {
          date: day,
          tasks: dayData?.tasks || [],
        };
      });

      setCalendarDays(daysWithTasks);
    } catch (error) {
      console.error('Failed to fetch calendar data:', error);
      // Fallback: show days without tasks
      setCalendarDays(days.map((day) => ({ date: day, tasks: [] })));
    }
  };

  const prevMonth = () => {
    setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() - 1));
  };

  const nextMonth = () => {
    setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() + 1));
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-800">日历视图</h2>
        <div className="flex items-center gap-4">
          <button
            onClick={prevMonth}
            className="px-3 py-1 hover:bg-gray-100 rounded-lg transition-colors"
          >
            ← 上月
          </button>
          <span className="text-lg font-semibold">
            {format(currentDate, 'yyyy年MM月', { locale: zhCN })}
          </span>
          <button
            onClick={nextMonth}
            className="px-3 py-1 hover:bg-gray-100 rounded-lg transition-colors"
          >
            下月 →
          </button>
        </div>
      </div>

      {/* Calendar Grid */}
      <div className="bg-white rounded-xl shadow-sm overflow-hidden">
        {/* Weekday headers */}
        <div className="grid grid-cols-7 bg-gray-50 border-b">
          {['日', '一', '二', '三', '四', '五', '六'].map((day) => (
            <div key={day} className="py-3 text-center text-sm font-medium text-gray-600">
              {day}
            </div>
          ))}
        </div>

        {/* Days grid */}
        <div className="grid grid-cols-7">
          {/* Empty cells for days before start of month */}
          {Array.from({ length: calendarDays[0]?.date.getDay() || 0 }).map((_, i) => (
            <div key={`empty-${i}`} className="min-h-[100px] bg-gray-50/50" />
          ))}

          {/* Actual days */}
          {calendarDays.map((day, index) => (
            <div
              key={index}
              className={`min-h-[100px] p-2 border-t border-r ${
                isToday(day.date) ? 'bg-blue-50' : ''
              } ${!isSameMonth(day.date, currentDate) ? 'bg-gray-50/50' : ''}`}
            >
              <div
                className={`text-sm mb-1 ${
                  isToday(day.date)
                    ? 'w-6 h-6 bg-primary text-white rounded-full flex items-center justify-center'
                    : ''
                }`}
              >
                {format(day.date, 'd')}
              </div>

              {/* Task indicators */}
              <div className="space-y-1">
                {day.tasks.slice(0, 3).map((task: any) => (
                  <div
                    key={task.id}
                    className={`text-xs px-2 py-1 rounded truncate ${
                      task.status === 'completed'
                        ? 'bg-green-100 text-green-700'
                        : 'bg-blue-100 text-blue-700'
                    }`}
                  >
                    {task.title}
                  </div>
                ))}
                {day.tasks.length > 3 && (
                  <div className="text-xs text-gray-500 text-center">
                    +{day.tasks.length - 3} 更多
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Calendar;
