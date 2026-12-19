/**
 * Legend panel showing data freshness categories.
 */

export function FreshnessPanel() {
  return (
    <div className="freshness-panel">
      <h2>Data Freshness</h2>
      <div className="freshness-legend">
        <div className="freshness-item">
          <span className="freshness-badge fresh">Fresh</span>
          <span className="freshness-desc">&lt; 1 hour old</span>
        </div>
        <div className="freshness-item">
          <span className="freshness-badge ageing">Ageing</span>
          <span className="freshness-desc">1-3 hours old</span>
        </div>
        <div className="freshness-item">
          <span className="freshness-badge stale">Stale</span>
          <span className="freshness-desc">&gt; 3 hours old</span>
        </div>
      </div>
    </div>
  );
}
