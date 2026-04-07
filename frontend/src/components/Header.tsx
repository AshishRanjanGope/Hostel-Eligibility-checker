import { MessageCircle } from 'lucide-react';
import { API_BASE_URL } from '../config';

interface HeaderProps {
  mode?: 'boys' | 'girls';
  toggleMode?: () => void;
}

export function Header({ mode, toggleMode }: HeaderProps) {
  const feedbackLink = "https://docs.google.com/forms/d/e/1FAIpQLScA-u4bjLpx5cslYUDz3Ea4K97DbWyLVWqXf7c9hl143mP8Eg/viewform?usp=sharing&ouid=103096565518962027986"; // Replace with your feedback form link

  return (
    <header className="bg-gradient-to-r from-[#1e3c72] via-[#2c3e50] to-[#1e3c72] text-white px-6 py-4 shadow-lg relative z-50">
      <div className="flex justify-between items-center max-w-7xl mx-auto">
        <h1 className="text-white flex items-center gap-2">
          <span className="text-2xl">🏠</span>
          CheckMyStay Portal
        </h1>
        <div className="flex items-center gap-3">
          {toggleMode && mode && (
            <div className="flex items-center bg-white/20 p-1 rounded-full shadow-inner relative overflow-hidden hidden sm:flex">
                <button
                  onClick={() => mode !== 'boys' && toggleMode()}
                  className={`relative z-10 px-4 py-1.5 rounded-full text-sm font-bold transition-all duration-300 ${mode === 'boys' ? 'text-blue-900 bg-white shadow-md' : 'text-white hover:text-white/80'}`}
                >
                  Boys Hostel
                </button>
                <button
                  onClick={() => mode !== 'girls' && toggleMode()}
                  className={`relative z-10 px-4 py-1.5 rounded-full text-sm font-bold transition-all duration-300 ${mode === 'girls' ? 'text-pink-600 bg-white shadow-md' : 'text-white hover:text-white/80'}`}
                >
                  Girls Hostel
                </button>
            </div>
          )}
          {toggleMode && mode && (
             <button 
             onClick={toggleMode}
             className="px-3 py-2 rounded-lg hover:bg-white/20 transition-all duration-300 hover:scale-110 active:scale-95 flex items-center justify-center text-xl bg-white/10 outline-none sm:hidden"
             title="Toggle Hostel Mode"
           >
             {mode === 'girls' ? '👩‍🎓' : '👨‍🎓'}
           </button>
          )}
          <a
            href={feedbackLink}
            target="_blank"
            rel="noopener noreferrer"
            className="px-4 py-2 bg-[#28a745] hover:bg-[#218838] text-white rounded-lg transition-all duration-300 flex items-center gap-2 shadow-md hover:shadow-xl hover:scale-110 hover:-translate-y-1 active:scale-95 animate-pulse-slow hidden sm:flex"
          >
            <MessageCircle className="w-4 h-4 animate-bounce" style={{ animationDuration: '2s' }} />
            Feedback
          </a>
          <a
            href={`${API_BASE_URL}/admin/login`}
            className="px-4 py-2 border-2 border-white/50 text-white rounded-lg hover:bg-white/20 hover:border-white transition-all duration-300 hover:scale-110 hover:-translate-y-1 active:scale-95 hover:shadow-xl relative overflow-hidden group hidden sm:block"
          >
            <span className="absolute inset-0 w-0 bg-white/10 transition-all duration-500 ease-out group-hover:w-full"></span>
            <span className="relative">Admin Login</span>
          </a>
        </div>
      </div>
    </header>
  );
}