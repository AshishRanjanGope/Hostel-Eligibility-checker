import React from 'react';

export function LinkedInPost() {
  return (
    // Changed 'my-8' to 'mt-24 mb-12' to give lots of space on top
    <div className="w-full flex justify-center mt-24 mb-12 px-4">
      <div 
        className="w-full overflow-hidden rounded-lg shadow-lg border border-gray-200 bg-white"
        style={{ maxWidth: '504px' }} 
      >
        <iframe 
          src="https://www.linkedin.com/embed/feed/update/urn:li:ugcPost:7411658455637278720?collapsed=1" 
          height="541" 
          width="100%" 
          frameBorder="0" 
          allowFullScreen={true} 
          title="Embedded post"
          className="block"
        ></iframe>
      </div>
    </div>
  );
}