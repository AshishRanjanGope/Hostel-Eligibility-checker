import { Heart } from 'lucide-react';

export function Footer() {
  return (
    <footer className="text-white py-6 mt-12 w-full z-10" style={{ background: 'linear-gradient(to right, #1e3c72, #2c3e50, #1e3c72)' }}>
      <div className="container mx-auto px-4 text-center">
        <div className="flex items-center justify-center gap-2">
          <span>Made with</span>
          <Heart className="w-5 h-5 text-red-500 fill-red-500 animate-pulse" />
          <span>by Ashish ⚡</span>
        </div>
        <p className="text-white/70 text-sm mt-2">
          © {new Date().getFullYear()} CheckMyStay Portal. All rights reserved.
        </p>
      </div>
    </footer>
  );
}
