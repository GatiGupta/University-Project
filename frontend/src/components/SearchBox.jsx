// import React from "react";

// export default function SearchBox({ country, setCountry, searchCountry }) {
//   return (
//     <div className="search-box">
//       <input
//         value={country}
//         onChange={(e) => setCountry(e.target.value)}
//         placeholder="Enter country (e.g., India)"
//       />
//       <button onClick={searchCountry}>Search</button>
//     </div>
//   );
// }

import React from "react";

export default function SearchBox({ country, setCountry, onSearch, loading }) {
  return (
    <div className="searchbox">
      <div className="input-group">
        <input
          value={country}
          onChange={(e) => setCountry(e.target.value)}
          placeholder="Type a country (e.g., Canada, India, Australia)"
          onKeyDown={(e) => e.key === "Enter" && onSearch()}
        />
        <button className="btn-primary" onClick={onSearch} disabled={loading}>
          {loading ? "Searching…" : "Search"}
        </button>
      </div>
      <div className="hints">
        <span className="hint">Tip: Try "Canada" or "United States"</span>
      </div>
    </div>
  );
}
