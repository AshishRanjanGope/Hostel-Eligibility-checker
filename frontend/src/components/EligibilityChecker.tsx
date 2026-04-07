import React, { useState } from "react";
import { Search, CheckCircle } from "lucide-react";
import { API_BASE_URL } from '../config';

// Define the interface for props to accept the callback
interface EligibilityCheckerProps {
  onResultFound: (data: any) => void;
}

export function EligibilityChecker({ onResultFound }: EligibilityCheckerProps) {
  const [rollNumber, setRollNumber] = useState("");
  const [loading, setLoading] = useState(false);
  const [isHovered, setIsHovered] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/check_eligibility`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ roll: rollNumber, hostel_type: "boys" })
        }
      );
      const data = await response.json();
      
      // PASS DATA UP TO PARENT INSTEAD OF SETTING LOCAL STATE
      onResultFound(data);

    } catch (error) {
      console.error("Connection error:", error);
      alert("Could not connect to the server. Make sure Flask is running!");
    } finally {
      setLoading(false);
    }
  };

  // --- RETURN ONLY THE FORM (Result logic moved to ResultView.tsx) ---
  return (
    <div
      className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-md transform transition-all duration-300 hover:scale-105 hover:shadow-3xl border-t-4 border-[#0d6efd]"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      <div className="flex items-center justify-center mb-6">
        <div className="bg-gradient-to-br from-[#0d6efd] to-[#0b5ed7] p-4 rounded-full shadow-lg">
          <CheckCircle className="w-8 h-8 text-white" />
        </div>
      </div>
      <h2 className="text-center mb-2 bg-gradient-to-r from-[#1e3c72] to-[#2c3e50] bg-clip-text text-transparent text-2xl font-black">
        Sirpur Boy's Hostel Eligibility
      </h2>
      <p className="text-center text-gray-500 mb-6 text-sm">
        Enter your roll number to find
      </p>
      <p className="text-center text-gray-500 mb-6 text-sm">
        "Will you get a hostel seat in Sirpur next year?"
      </p>
      <form onSubmit={handleSubmit}>
        <div className="mb-6">
          <div className="relative">
            <input
              type="text"
              value={rollNumber}
              onChange={(e) => setRollNumber(e.target.value)}
              className="w-full px-4 py-3 pl-12 border-2 border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0d6efd] focus:border-transparent transition-all duration-300"
              placeholder="e.g., 2511XXXX"
              required
            />
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          </div>
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-gradient-to-r from-[#0d6efd] to-[#0b5ed7] text-white py-3 rounded-lg hover:from-[#0b5ed7] hover:to-[#0a58ca] transition-all duration-300 shadow-md hover:shadow-xl transform hover:-translate-y-1 disabled:opacity-70 disabled:cursor-not-allowed"
        >
          {loading ? "Checking..." : "Check Eligibility"}
        </button>
      </form>
    </div>
  );
}