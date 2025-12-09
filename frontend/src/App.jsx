// import React, { useState, useEffect } from "react";
// import axios from "axios";
// import SearchBox from "./components/SearchBox";
// import UniversityCard from "./components/UniversityCard";
// import "./App.css";

// const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000/api";

// export default function App() {
//   const [country, setCountry] = useState("");
//   const [province, setProvince] = useState("");
//   const [provinces, setProvinces] = useState([]);
//   const [universities, setUniversities] = useState([]);

//   useEffect(() => {
//     if (!country) {
//       setProvinces([]);
//       return;
//     }
//     // fetch provinces for this country
//     axios
//       .get(`${API_BASE}/provinces?country=${encodeURIComponent(country)}`)
//       .then((res) => setProvinces(res.data || []))
//       .catch(() => setProvinces([]));
//   }, [country]);

//   const searchCountry = () => {
//     setProvince("");
//     axios
//       .get(`${API_BASE}/universities?country=${encodeURIComponent(country)}`)
//       .then((res) => setUniversities(res.data || []))
//       .catch(() => setUniversities([]));
//   };

//   const filterProvince = () => {
//     axios
//       .get(
//         `${API_BASE}/universities/province?country=${encodeURIComponent(
//           country
//         )}&province=${encodeURIComponent(province)}`
//       )
//       .then((res) => setUniversities(res.data || []))
//       .catch(() => setUniversities([]));
//   };

//   return (
//     <div className="app-root">
//       <h1>University Search</h1>

//       <SearchBox
//         country={country}
//         setCountry={setCountry}
//         searchCountry={searchCountry}
//       />

//       {provinces.length > 0 && (
//         <div className="province-filter">
//           <label>State / Province: </label>
//           <select
//             value={province}
//             onChange={(e) => setProvince(e.target.value)}
//           >
//             <option value="">-- select --</option>
//             {provinces.map((p, i) => (
//               <option key={i} value={p}>
//                 {p}
//               </option>
//             ))}
//           </select>
//           <button onClick={filterProvince}>Filter</button>
//         </div>
//       )}

//       <div className="cards">
//         {universities.map((u) => (
//           <UniversityCard key={u.id} uni={u} />
//         ))}
//       </div>
//     </div>
//   );
// }



import React, { useEffect, useState } from "react";
import axios from "axios";
import SearchBox from "./components/SearchBox";
import UniversityCard from "./components/UniversityCard";
import "./index.css";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000/api";

export default function App() {
  const [country, setCountry] = useState("");
  const [province, setProvince] = useState("");
  const [provinces, setProvinces] = useState([]);
  const [universities, setUniversities] = useState([]);
  const [loading, setLoading] = useState(false);
  const [provLoading, setProvLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!country) {
      setProvinces([]);
      return;
    }
    setProvLoading(true);
    axios
      .get(`${API_BASE}/provinces?country=${encodeURIComponent(country)}`)
      .then((res) => setProvinces(res.data || []))
      .catch((err) => {
        console.error(err);
        setProvinces([]);
      })
      .finally(() => setProvLoading(false));
  }, [country]);

  function searchCountry() {
    if (!country.trim()) return;
    setLoading(true);
    setError("");
    setProvince("");
    axios
      .get(`${API_BASE}/universities?country=${encodeURIComponent(country)}`)
      .then((res) => {
        setUniversities(res.data || []);
        if ((res.data || []).length === 0) {
          setError("No universities found for that country. Try another.");
        }
      })
      .catch((err) => {
        console.error(err);
        setError("Failed to fetch universities. Check backend.");
        setUniversities([]);
      })
      .finally(() => setLoading(false));
  }

  function filterProvince() {
    if (!country.trim() || !province) return;
    setLoading(true);
    setError("");
    axios
      .get(
        `${API_BASE}/universities/province?country=${encodeURIComponent(
          country
        )}&province=${encodeURIComponent(province)}`
      )
      .then((res) => {
        setUniversities(res.data || []);
      })
      .catch((err) => {
        console.error(err);
        setError("Failed to filter by province.");
        setUniversities([]);
      })
      .finally(() => setLoading(false));
  }

  return (
    <div className="app-container">
      <header className="app-header">
        <div className="header-left">
          <h1>UniFinder</h1>
          <p className="sub">Search universities by country & state — download cards as JPEG</p>
        </div>
        <div className="header-right">
          <div className="logo-badge">🎓</div>
        </div>
      </header>

      <main className="main">
        <section className="search-panel card-glass">
          <SearchBox
            country={country}
            setCountry={setCountry}
            onSearch={searchCountry}
            loading={loading}
          />

          <div className="controls-row">
            <div className="province-wrapper">
              <label className="small-label">State / Province</label>
              {provLoading ? (
                <div className="small-muted">Loading provinces…</div>
              ) : provinces.length > 0 ? (
                <div className="prov-row">
                  <select
                    value={province}
                    onChange={(e) => setProvince(e.target.value)}
                  >
                    <option value="">All provinces</option>
                    {provinces.map((p, idx) => (
                      <option key={idx} value={p}>
                        {p}
                      </option>
                    ))}
                  </select>
                  <button className="btn-outline" onClick={filterProvince}>
                    Apply
                  </button>
                </div>
              ) : (
                <div className="small-muted">No provinces available</div>
              )}
            </div>

            <div className="stats">
              <div>
                <span className="muted">Results</span>
                <div className="count">{universities.length}</div>
              </div>
            </div>
          </div>

          {error && <div className="error">{error}</div>}
        </section>

        <section className="results">
          {loading ? (
            <div className="spinner-area">
              <div className="spinner" />
              <div className="small-muted">Fetching universities…</div>
            </div>
          ) : universities.length === 0 ? (
            <div className="empty-state card-glass">
              <h3>Give it a try</h3>
              <p>Enter a country name (e.g., India, Canada, Australia) and click Search.</p>
            </div>
          ) : (
            <div className="cards-grid">
              {universities.map((u) => (
                <UniversityCard key={u.id} uni={u} />
              ))}
            </div>
          )}
        </section>
      </main>

      <footer className="app-footer">
        <small>Built with ❤️ • Data from Hipolabs / Hipo</small>
      </footer>
    </div>
  );
}
