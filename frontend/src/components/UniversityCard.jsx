// import React from "react";
// import * as htmlToImage from "html-to-image";

// export default function UniversityCard({ uni }) {
//   const downloadCard = async () => {
//     const node = document.getElementById(`card-${uni.id}`);
//     if (!node) return;
//     try {
//       const dataUrl = await htmlToImage.toJpeg(node, { quality: 0.95 });
//       const link = document.createElement("a");
//       link.download = `${uni.name.replace(/[^a-z0-9]/gi, "_")}.jpeg`;
//       link.href = dataUrl;
//       link.click();
//     } catch (err) {
//       console.error("Failed to download image:", err);
//     }
//   };

//   return (
//     <div id={`card-${uni.id}`} className="card">
//       <h3>{uni.name}</h3>
//       <p>
//         <strong>Country:</strong> {uni.country}
//       </p>
//       {uni.state_province && (
//         <p>
//           <strong>State:</strong> {uni.state_province}
//         </p>
//       )}
//       {uni.website && (
//         <p>
//           <a href={uni.website} target="_blank" rel="noreferrer">
//             Visit Website
//           </a>
//         </p>
//       )}
//       <button onClick={downloadCard}>Download JPEG</button>
//     </div>
//   );
// }

import React, { useRef } from "react";
import * as htmlToImage from "html-to-image";

/**
 * University card:
 * - Shows name, country, state, domain chips
 * - Download as JPEG (uses html-to-image)
 */
export default function UniversityCard({ uni }) {
  const nodeRef = useRef(null);

  async function downloadCard() {
    const node = nodeRef.current;
    if (!node) return;
    try {
      const dataUrl = await htmlToImage.toJpeg(node, { quality: 0.95 });
      const link = document.createElement("a");
      // sanitize filename
      const safe = (uni.name || "university").replace(/[^a-z0-9_\-]/gi, "_");
      link.download = `${safe}.jpeg`;
      link.href = dataUrl;
      link.click();
    } catch (err) {
      console.error("Download failed", err);
      alert("Failed to export image. Check console for details.");
    }
  }

  return (
    <div className="uni-card card-glass" ref={nodeRef} id={`card-${uni.id}`}>
      <div className="card-top">
        <div className="title">
          <h3>{uni.name}</h3>
          <div className="meta">
            <span className="badge">{uni.country}</span>
            {uni.state_province ? <span className="muted small"> • {uni.state_province}</span> : null}
          </div>
        </div>
        <div className="actions">
          <button className="btn-icon" onClick={downloadCard} title="Download card as JPEG">
            ⤓
          </button>
        </div>
      </div>

      <div className="card-body">
        {uni.website ? (
          <a className="website" href={uni.website} target="_blank" rel="noreferrer">
            Visit website ↗
          </a>
        ) : (
          <div className="small-muted">No website available</div>
        )}

        <div className="chips">
          {(uni.domains || []).slice(0, 3).map((d, i) => (
            <span key={i} className="chip">{d}</span>
          ))}
        </div>
      </div>

      <div className="card-footer">
        <span className="muted">Alpha code: {uni.alpha_two_code || "—"}</span>
      </div>
    </div>
  );
}
