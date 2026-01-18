function ResultsDisplay({ clips, onReset }) {
    return (
        <div className="results">
            <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '1.5rem'
            }}>
                <h2 className="results__title">Top 3 Clips Found</h2>
                <button className="btn btn--secondary" onClick={onReset}>
                    <span>refresh</span>
                    Analyze Another Video
                </button>
            </div>

            <div className="clips-list">
                {clips.map((clip) => (
                    <div key={clip.rank} className="clip-card">
                        <div className="clip-card__header">
                            <div className="clip-card__rank">
                                <div className="clip-card__badge">
                                    {clip.rank}
                                </div>
                                <span className="clip-card__label">
                                    {clip.rank === 1 ? 'Best Clip' : clip.rank === 2 ? 'Second Best' : 'Third Best'}
                                </span>
                            </div>
                            <span className="clip-card__score">
                                Score: {clip.score}/100
                            </span>
                        </div>

                        <div className="clip-card__time">
                            <div className="clip-card__time-block">
                                <span className="clip-card__time-label">Start</span>
                                <span className="clip-card__time-value">{clip.start_time}</span>
                            </div>
                            <span className="clip-card__arrow">-</span>
                            <div className="clip-card__time-block">
                                <span className="clip-card__time-label">End</span>
                                <span className="clip-card__time-value">{clip.end_time}</span>
                            </div>
                            <div className="clip-card__time-block" style={{ marginLeft: 'auto' }}>
                                <span className="clip-card__time-label">Duration</span>
                                <span className="clip-card__time-value">
                                    {Math.round(clip.end_seconds - clip.start_seconds)}s
                                </span>
                            </div>
                        </div>

                        <p className="clip-card__explanation">
                            {clip.explanation}
                        </p>

                        {clip.details && (
                            <div className="score-details">
                                <div className="score-item">
                                    <div className="score-item__label">Audio</div>
                                    <div className="score-item__value">{clip.details.audio_score}</div>
                                </div>
                                <div className="score-item">
                                    <div className="score-item__label">Content</div>
                                    <div className="score-item__value">{clip.details.content_score}</div>
                                </div>
                                <div className="score-item">
                                    <div className="score-item__label">Visual</div>
                                    <div className="score-item__value">{clip.details.visual_score}</div>
                                </div>
                            </div>
                        )}
                    </div>
                ))}
            </div>

            <div style={{
                marginTop: '2rem',
                padding: '1.5rem',
                background: 'var(--bg-secondary)',
                borderRadius: 'var(--radius-lg)',
                textAlign: 'center'
            }}>
                <p style={{ color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                    Analysis Complete
                </p>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                    These clips were selected based on audio energy, speech content, and visual dynamics.
                </p>
            </div>
        </div>
    )
}

export default ResultsDisplay
