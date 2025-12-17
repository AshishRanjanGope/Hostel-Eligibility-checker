import { useEffect, useState } from 'react';
import { Bell, Calendar, TrendingUp } from 'lucide-react';
import { API_BASE_URL } from '../config';
// Data format from your Database/API
interface ApiNotice {
  id: number;
  title: string;       // <--- Matches your API now
  content: string;     // <--- Matches your API now
  category: string;
  created_at: string;
}

// UI format for the component
interface Notice {
  id: number;
  title: string;
  date: string;
  content: string;
  important: boolean;
}

export function NoticeSection() {
  const [notices, setNotices] = useState<Notice[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Direct connection to Python
    fetch(`${API_BASE_URL}/api/notices`)
      .then((res) => res.json())
      .then((data: ApiNotice[]) => {
        // Transform API data to match your UI exactly
        const formattedNotices = data.map((item) => ({
          id: item.id,
          // FIX 1: Use the real title from the database
          title: item.title, 
          date: item.created_at,
          // FIX 2: Use 'item.content' (API) instead of 'item.message'
          content: item.content, 
          
          // Logic for the "Important" badge
          important: ['Urgent', 'Results', 'Important'].includes(item.category)
        }));
        setNotices(formattedNotices);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Error fetching notices:", err);
        setLoading(false);
      });
  }, []);

  return (
    <div className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-2xl transform transition-all duration-300 hover:shadow-3xl border-t-4 border-[#ffc107]">
      {/* ... (Keep the rest of your return code exactly the same) ... */}
      
      {/* Just to be safe, here is the header again so you don't lose it */}
      <div className="flex items-center gap-3 mb-6">
        <div className="bg-gradient-to-br from-[#ffc107] to-[#ff9800] p-3 rounded-full shadow-lg">
          <Bell className="w-6 h-6 text-white" />
        </div>
        <h2 className="text-[#2c3e50] bg-gradient-to-r from-[#1e3c72] to-[#2c3e50] bg-clip-text text-transparent text-xl font-bold">
          Notice Board
        </h2>
        <TrendingUp className="w-5 h-5 text-[#28a745] ml-auto" />
      </div>
      
      <div className="space-y-4 max-h-[500px] overflow-y-auto pr-2 scrollbar-thin">
        {loading ? (
           <p className="text-center text-gray-400 py-4">Checking for updates...</p>
        ) : notices.length === 0 ? (
           <p className="text-center text-gray-400 py-4">No new notices.</p>
        ) : (
          notices.map((notice, index) => (
            <div
              key={notice.id}
              className={`border-l-4 ${
                notice.important ? 'border-[#dc3545]' : 'border-[#0d6efd]'
              } bg-gradient-to-r from-gray-50 to-white p-5 rounded-r-xl hover:from-blue-50 hover:to-white transition-all duration-300 transform hover:-translate-y-1 hover:shadow-lg cursor-pointer group`}
              style={{ animationDelay: `${index * 100}ms` }}
            >
              <div className="flex justify-between items-start mb-2">
                <h3 className="text-gray-900 font-semibold group-hover:text-[#0d6efd] transition-colors duration-300 flex items-center gap-2">
                  {notice.title}
                  
                  {notice.important && (
                    <span className="text-xs bg-gradient-to-r from-[#dc3545] to-[#c82333] text-white px-3 py-1 rounded-full shadow-md animate-pulse">
                      Important
                    </span>
                  )}
                </h3>

                <div className="flex items-center gap-1 text-gray-500 text-sm bg-gray-100 px-3 py-1 rounded-full whitespace-nowrap">
                  <Calendar className="w-4 h-4" />
                  <span>{new Date(notice.date).toLocaleDateString()}</span>
                </div>
              </div>

              <p className="text-gray-600 leading-relaxed text-sm">
                {notice.content}
              </p>
            </div>
          ))
        )}
      </div>
    </div>
  );
}