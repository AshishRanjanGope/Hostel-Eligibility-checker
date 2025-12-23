import { Lightbulb, Target, Users, Zap } from 'lucide-react';

export function DevelopersVision() {
  return (
    <div className="bg-white/95 backdrop-blur-sm rounded-2xl shadow-2xl p-8 w-full max-w-4xl transform transition-all duration-300 hover:shadow-3xl border-t-4 border-gradient-to-r from-purple-500 to-blue-500">
      <div className="flex items-center gap-3 mb-6">
        <div className="bg-gradient-to-br from-purple-500 to-blue-500 p-3 rounded-full shadow-lg">
          <Lightbulb className="w-6 h-6 text-white" />
        </div>
        <h2 className="bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
          Developer's Vision
        </h2>
      </div>

      <div className="space-y-6">
        {/* Main vision statement */}
        <div className="bg-gradient-to-r from-purple-50 to-blue-50 p-6 rounded-xl border-l-4 border-purple-500">
          <p className="text-gray-700 leading-relaxed">
            "As a developer and student myself, I understand the challenges and anxieties that come with hostel allocation. 
            The CheckMyStay Portal was born from a simple idea: <span className="text-purple-600">to remove the dilemma of getting a hostel seat,next year</span>."
          </p>
          <p className="text-gray-600 mt-3 italic">- Ashish Ranjan Gope '28⚡, Creator of CheckMyStay Portal</p>
        </div>

        {/* Key motivations */}
        <div className="grid md:grid-cols-3 gap-4">
          <div className="bg-white p-5 rounded-xl shadow-md hover:shadow-lg transition-all duration-300 border border-purple-100">
            <div className="flex items-center gap-2 mb-3">
              <Target className="w-5 h-5 text-purple-500" />
              <h3 className="text-gray-800">Removes Confusion</h3>
            </div>
            <p className="text-gray-600 text-sm">
              Your confusion will clear in a simple step: Enter Roll Number, Get Eligibility Status.
            </p>
          </div>

          <div className="bg-white p-5 rounded-xl shadow-md hover:shadow-lg transition-all duration-300 border border-blue-100">
            <div className="flex items-center gap-2 mb-3">
              <Users className="w-5 h-5 text-blue-500" />
              <h3 className="text-gray-800">Saves Time</h3>
            </div>
            <p className="text-gray-600 text-sm">
              Automation of eligibility checking saves valuable time for students.
            </p>
          </div>

          <div className="bg-white p-5 rounded-xl shadow-md hover:shadow-lg transition-all duration-300 border border-indigo-100">
            <div className="flex items-center gap-2 mb-3">
              <Zap className="w-5 h-5 text-indigo-500" />
              <h3 className="text-gray-800">Early Preparation for your next step</h3>
            </div>
            <p className="text-gray-600 text-sm">
              If you are not eligible, you have ample time to plan alternatives. You can find your hostel outside the campus as per your convenience before the allocation list comes out.
            </p>
          </div>
        </div>

        {/* The story */}
        <div className="bg-gradient-to-r from-gray-50 to-slate-50 p-6 rounded-xl">
          <h3 className="text-gray-800 mb-3 flex items-center gap-2">
            <span className="text-xl">💡</span>
            The Story Behind CheckMyStay
          </h3>
          <p className="text-gray-700 leading-relaxed mb-3">
            In my first year, I was anxious after receiving my first-semester results. The allocation for the Sirpur hostel is strictly based on first-semester SPI. My grades were average—neither exceptional nor poor—leaving me in a dilemma: Would I secure a spot in Sirpur next year?
          </p>
          <p className="text-gray-700 leading-relaxed">
            Initially, I had to manually ask every student in my category for their SPI to calculate my rank, which I then cross-referenced with previous years' data from the college website. This process was incredibly time-consuming. To solve this, I leveraged modern technology to automate the entire workflow.
          </p>
        </div>

        {/* Future vision */}
        <div className="bg-gradient-to-r from-purple-500 to-blue-500 p-6 rounded-xl text-white">
          <h3 className="mb-3 flex items-center gap-2">
            <span className="text-xl">🚀</span>
            Looking Ahead
          </h3>
          <p className="leading-relaxed">
            This is just the beginning. I envision expanding CheckMyStay to include students of all Academic Years- Boys as well as Girls. Some new features will be coming up in the future, stay tuned.
          </p>
        </div>
      </div>
    </div>
  );
}
