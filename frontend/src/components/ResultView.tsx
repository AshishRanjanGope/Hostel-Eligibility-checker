import { CheckCircle, XCircle, AlertTriangle, ArrowLeft, AlertCircle } from 'lucide-react';
import { API_BASE_URL } from '../config';

function getOrdinalSuffix(i: number) {
  var j = i % 10,
      k = i % 100;
  if (j == 1 && k != 11) {
      return i + "st";
  }
  if (j == 2 && k != 12) {
      return i + "nd";
  }
  if (j == 3 && k != 13) {
      return i + "rd";
  }
  return i + "th";
}

interface ResultData {
  status: string;
  name?: string;
  roll?: string;
  branch?: string;
  category?: string;
  cpi?: number;
  rank?: number;
  total_seats?: number;
  wait?: number;
  gender?: string;
  hostel_type?: string;
  required_gender?: string;
  higher_cpi_students?: { name: string; roll: string; cpi: number; category?: string }[];
  category_higher_cpi_students?: { name: string; roll: string; cpi: number; category?: string }[];
  category_overall_rank?: number;
}

interface ResultViewProps {
  data: ResultData;
  onBack: () => void;
}

export function ResultView({ data, onBack }: ResultViewProps) {
  return (
    // CHANGED: max-w-lg -> max-w-md to make it compact
    <div className="w-full max-w-md mx-auto animate-fade-in-up flex flex-col items-center">
      
      {/* ----------------- CASE 1: ELIGIBLE ----------------- */}
      {data.status === 'eligible' && (
        <div className="bg-white w-full rounded-2xl shadow-xl overflow-hidden border-t-4 border-green-500">
          {/* Header */}
          <div className="p-6 text-center bg-green-50 border-b border-green-100">
             <div className="mx-auto bg-green-100 p-3 rounded-full w-14 h-14 flex items-center justify-center mb-2 shadow-sm">
               <CheckCircle className="w-7 h-7 text-green-600" />
             </div>
             <h3 className="text-xl font-bold text-green-700">Congratulations!</h3>
             <p className="text-green-800 text-sm font-medium">You are Selected.</p>
          </div>
          
          {/* Content */}
          <div className="p-6 space-y-3 text-gray-700 text-sm">
             <div className="pb-2 border-b border-gray-100 mb-2">
               <p className="text-xs text-gray-400 uppercase tracking-wider font-bold">Student Details</p>
             </div>
             
             <div className="space-y-1.5">
               <div className="flex justify-between">
                 <span className="text-gray-500">Name:</span>
                 <span className="font-bold text-gray-900 text-right">{data.name}</span>
               </div>
               <div className="flex justify-between">
                 <span className="text-gray-500">Roll No:</span>
                 <span className="font-bold text-gray-900">{data.roll}</span>
               </div>
               <div className="flex justify-between">
                 <span className="text-gray-500">Branch:</span>
                 <span className="font-bold text-gray-900">{data.branch}</span>
               </div>
               <div className="flex justify-between">
                 <span className="text-gray-500">Category:</span>
                 <span className="font-bold text-gray-900">{data.category}</span>
               </div>
               <div className="flex justify-between">
                 <span className="text-gray-500">CPI:</span>
                 <span className="font-bold text-gray-900">{data.cpi}</span>
               </div>
             </div>
             
             {/* Rank Badge */}
             <div className="mt-4 bg-green-50 p-3 rounded-lg border border-green-100 text-center">
               <p className="font-bold text-green-900 text-base">
                 Rank: #{data.rank} <span className="text-xs font-normal text-green-700 opacity-75">/ {data.total_seats} seats</span>
               </p>
             </div>

             {data.hostel_type === 'girls' && (
               <div className="bg-pink-50 border border-pink-100 rounded-lg p-3 flex items-start gap-2 mt-2">
                  <AlertCircle className="w-4 h-4 text-pink-600 mt-0.5 flex-shrink-0" />
                  <p className="text-pink-800 text-xs leading-relaxed font-semibold">
                    Seat are allotted regardless of category
                  </p>
               </div>
             )}

          </div>
        </div>
      )}

      {/* ----------------- CASE 2: WAITLIST ----------------- */}
      {data.status === 'waitlist' && (
        <div className="bg-white w-full rounded-2xl shadow-xl overflow-hidden border-t-4 border-red-500">
          <div className="p-5 text-center bg-red-50 border-b border-red-100">
             <div className="mx-auto bg-red-100 p-3 rounded-full w-14 h-14 flex items-center justify-center mb-2 shadow-sm">
               <AlertTriangle className="w-7 h-7 text-red-600" />
             </div>
             <h3 className="text-lg font-bold text-red-700">Not Selected Right Now</h3>
          </div>

          <div className="p-6 space-y-3 text-gray-700 text-sm">
             {/* Compact Details List */}
             <div className="space-y-1.5 pb-3 border-b border-gray-100">
               <div className="flex justify-between">
                 <span className="text-gray-500">Name:</span>
                 <span className="font-bold text-gray-900 text-right">{data.name}</span>
               </div>
               <div className="flex justify-between">
                 <span className="text-gray-500">Roll:</span>
                 <span className="font-bold text-gray-900">{data.roll}</span>
               </div>
               <div className="flex justify-between">
                  <span className="text-gray-500">Branch/Cat:</span>
                  <span className="font-bold text-gray-900">{data.branch} / {data.category}</span>
               </div>
               <div className="flex justify-between">
                  <span className="text-gray-500">CPI:</span>
                  <span className="font-bold text-gray-900">{data.cpi}</span>
               </div>
             </div>

             <div className="grid grid-cols-2 gap-3 mt-2">
                <div className="bg-gray-50 p-2 rounded-lg text-center border border-gray-200">
                  <span className="block text-[10px] text-gray-500 uppercase font-bold">Your Rank</span>
                  <span className="font-bold text-lg text-gray-800">{data.rank}</span>
                </div>
                <div className="bg-gray-50 p-2 rounded-lg text-center border border-gray-200">
                  <span className="block text-[10px] text-gray-500 uppercase font-bold">Seats</span>
                  <span className="font-bold text-lg text-gray-800">{data.total_seats}</span>
                </div>
             </div>

             <div className="bg-blue-50 border border-blue-100 rounded-lg p-3 flex items-start gap-2 mt-2">
                <AlertCircle className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                <p className="text-blue-800 text-xs leading-relaxed">
                  You need <strong>{data.wait}</strong> student{data.wait && data.wait > 1 ? 's' : ''} to withdraw to get a seat.
                </p>
             </div>

             {data.hostel_type === 'girls' && (
               <div className="bg-pink-50 border border-pink-100 rounded-lg p-3 flex items-start gap-2 mt-2">
                  <AlertCircle className="w-4 h-4 text-pink-600 mt-0.5 flex-shrink-0" />
                  <p className="text-pink-800 text-xs leading-relaxed font-semibold">
                    Seat are allotted regardless of category
                  </p>
               </div>
             )}
          </div>
        </div>
      )}

      {/* ----------------- CASE 3: GENDER ERROR ----------------- */}
      {data.status === 'not_eligible_gender' && (
        <div className="bg-white w-full rounded-2xl shadow-xl p-6 border-t-4 border-orange-500 text-center">
           <div className="mx-auto bg-orange-100 p-3 rounded-full w-14 h-14 flex items-center justify-center mb-3">
             <XCircle className="w-7 h-7 text-orange-600" />
           </div>
           <h4 className="text-lg font-bold text-gray-800 mb-1">{data.name}</h4>
           <p className="text-sm text-gray-500 mb-4">{data.roll}</p>
           
           <div className="bg-orange-50 border border-orange-200 rounded-lg p-3 text-orange-800 text-sm font-medium">
             ❌ Only <b>{data.required_gender === 'female' ? 'Female' : 'Male'}</b> students are eligible.
           </div>
        </div>
      )}

      {/* ----------------- CASE 4: NOT FOUND ----------------- */}
      {(data.status === 'not_found' || data.status === 'no_seat_defined') && (
        <div className="bg-white w-full rounded-2xl shadow-xl p-6 border-t-4 border-red-500 text-center">
           <div className="mx-auto bg-red-100 p-3 rounded-full w-14 h-14 flex items-center justify-center mb-3">
             <XCircle className="w-7 h-7 text-red-600" />
           </div>
           
           <h3 className="text-lg font-bold text-red-700 mb-2">
             {data.status === 'not_found' ? 'Roll Number Not Found' : 'Configuration Error'}
           </h3>
           <p className="text-sm text-gray-500">
             {data.status === 'not_found' 
               ? "Please check the number and try again." 
               : `Seat limits not defined for ${data.branch} / ${data.category}.`}
           </p>
        </div>
      )}


      {/* ---------------- NEW: COMPETITION LIST ---------------- */}
      {(data.status === 'eligible' || data.status === 'waitlist') && data.higher_cpi_students && (
        <div className="w-full mt-6 bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-100">
          <div className="p-4 border-b border-gray-100 bg-blue-50">
            <h4 className="text-sm font-bold text-blue-900 flex justify-between items-center">
              <span>Merit Standings</span>
              <span className="bg-blue-200 text-blue-800 text-xs px-2 py-0.5 rounded-full">{data.higher_cpi_students.length} Above/Equal</span>
            </h4>
            <p className="text-xs text-blue-700 mt-1">Students in your branch with &gt;= CPI</p>
          </div>
          <div className="max-h-64 overflow-y-auto w-full">
            {data.higher_cpi_students.length === 0 ? (
              <div className="p-4 text-center text-sm text-gray-500">No students found above your CPI.</div>
            ) : (
              <table className="w-full text-left text-xs text-gray-600">
                <thead className="bg-gray-50 sticky top-0 border-b border-gray-100">
                  <tr>
                    <th className="px-4 py-2 font-semibold">Rank</th>
                    <th className="px-4 py-2 font-semibold">Name</th>
                    <th className="px-4 py-2 font-semibold">Category</th>
                    <th className="px-4 py-2 font-semibold text-right">CPI</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {data.higher_cpi_students.map((student, idx) => (
                    <tr key={idx} className={`hover:bg-gray-50 transition-colors ${student.roll === data.roll ? 'bg-indigo-50/50' : ''}`}>
                      <td className="px-4 py-3 text-gray-500">#{idx + 1}</td>
                      <td className={`px-4 py-3 font-medium ${student.roll === data.roll ? 'text-indigo-700' : 'text-gray-900'}`}>
                        {student.name} {student.roll === data.roll ? ' (You)' : ''}
                      </td>
                      <td className="px-4 py-3 text-xs text-gray-500">{student.category || '-'}</td>
                      <td className="px-4 py-3 text-right font-semibold text-gray-700">{student.cpi.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      )}

      {/* ---------------- NEW: CATEGORY COMPETITION LIST ---------------- */}
      {(data.status === 'eligible' || data.status === 'waitlist') && data.category_higher_cpi_students && (
        <div className="w-full mt-6 bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-100">
          <div className="p-4 border-b border-gray-100 bg-orange-50">
            <h4 className="text-sm font-bold text-orange-900 flex justify-between items-center">
              <span>Category Standings</span>
              <span className="bg-orange-200 text-orange-800 text-xs px-2 py-0.5 rounded-full">{data.category_higher_cpi_students.length} Above/Equal</span>
            </h4>
            <p className="text-xs text-orange-700 mt-1">Students in your category ({data.category}) with &gt;= CPI</p>
          </div>
          <div className="max-h-64 overflow-y-auto w-full">
            {data.category_higher_cpi_students.length === 0 ? (
              <div className="p-4 text-center text-sm text-gray-500">No students found above your CPI in your category.</div>
            ) : (
              <table className="w-full text-left text-xs text-gray-600">
                <thead className="bg-gray-50 sticky top-0 border-b border-gray-100">
                  <tr>
                    <th className="px-4 py-2 font-semibold">Rank</th>
                    <th className="px-4 py-2 font-semibold">Name</th>
                    <th className="px-4 py-2 font-semibold">Category</th>
                    <th className="px-4 py-2 font-semibold text-right">CPI</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {data.category_higher_cpi_students.map((student, idx) => (
                    <tr key={idx} className={`hover:bg-gray-50 transition-colors ${student.roll === data.roll ? 'bg-orange-50/50' : ''}`}>
                      <td className="px-4 py-3 text-gray-500">#{idx + 1}</td>
                      <td className={`px-4 py-3 font-medium ${student.roll === data.roll ? 'text-orange-700' : 'text-gray-900'}`}>
                        {student.name} {student.roll === data.roll ? ' (You)' : ''}
                      </td>
                      <td className="px-4 py-3 text-xs text-gray-500">{student.category || '-'}</td>
                      <td className="px-4 py-3 text-right font-semibold text-gray-700">{student.cpi.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      )}

      {/* ---------------- NEW: CATEGORY OPEN ALLOCATION STATS ---------------- */}
      {(data.status === 'eligible' || data.status === 'waitlist') && 
       data.category_higher_cpi_students && 
       data.category !== 'Open' && (
        <div className="w-full mt-4 bg-indigo-50 border border-indigo-200 rounded-xl p-4 text-sm text-indigo-800 shadow-sm leading-relaxed">
          <p className="font-medium">
            You are ranked <span className="font-bold text-pink-600 text-[15px] px-0.5">{data.category_overall_rank ?? data.category_higher_cpi_students.length}</span> overall in your category, but you hold the <span className="font-bold text-pink-600 text-[15px] px-0.5">{getOrdinalSuffix(data.rank || 0)}</span> seat within your category's quota. This indicates that <span className="font-bold text-pink-600 text-[15px] px-0.5">{(data.category_overall_rank ?? data.category_higher_cpi_students.length) - (data.rank || 0)}</span> student(s) from your category have secured a seat through the Open allocation.
          </p>
        </div>
      )}

      {/* ----------------- UPDATED BUTTON ----------------- */}
      {/* ----------------- UPDATED BUTTON ----------------- */}
      <button 
        onClick={onBack}
        className="mt-12 px-6 py-2.5 rounded-lg bg-[#2c3e50] text-white font-semibold hover:bg-[#1e2b3c] border border-transparent hover:border-white/20 transition-all duration-300 shadow-xl flex items-center gap-2"
      >
        <ArrowLeft size={18} /> Check Another Roll Number
      </button>

    </div>
  );
}