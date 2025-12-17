import { MessageCircle } from 'lucide-react';
import { API_BASE_URL } from '../config';

export function Header() {
  const feedbackLink = "https://docs.google.com/forms/d/e/1FAIpQLScA-u4bjLpx5cslYUDz3Ea4K97DbWyLVWqXf7c9hl143mP8Eg/viewform?usp=sharing&ouid=103096565518962027986"; // Replace with your feedback form link

  return (
    <header className="bg-gradient-to-r from-[#1e3c72] via-[#2c3e50] to-[#1e3c72] text-white px-6 py-4 shadow-lg">
      <div className="flex justify-between items-center max-w-7xl mx-auto">
        <h1 className="text-white flex items-center gap-2">
          <span className="text-2xl">🏠</span>
          CheckMyStay Portal
        </h1>
        <div className="flex items-center gap-3">
          <a
            href={feedbackLink}
            target="_blank"
            rel="noopener noreferrer"
            className="px-4 py-2 bg-[#28a745] hover:bg-[#218838] text-white rounded-lg transition-all duration-300 flex items-center gap-2 shadow-md hover:shadow-xl hover:scale-110 hover:-translate-y-1 active:scale-95 animate-pulse-slow"
          >
            <MessageCircle className="w-4 h-4 animate-bounce" style={{ animationDuration: '2s' }} />
            Feedback
          </a>
          <button className="px-4 py-2 border-2 border-white/50 rounded-lg hover:bg-white/20 hover:border-white transition-all duration-300 hover:scale-110 hover:-translate-y-1 active:scale-95 hover:shadow-xl relative overflow-hidden group">
            <span className="absolute inset-0 w-0 bg-white/10 transition-all duration-500 ease-out group-hover:w-full"></span>
            <span className="relative"><a 
  href={`${API_BASE_URL}/admin/login`}
  className="px-4 py-2 rounded-lg bg-transparent border border-white text-white hover:bg-white/10 transition-colors"
>
  Admin Login
</a></span>
          </button>
        </div>
      </div>
    </header>
  );
}