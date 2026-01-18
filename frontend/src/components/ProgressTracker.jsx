import { useEffect, useRef } from 'react'

function ProgressTracker({ taskId, onStatusUpdate }) {
    const intervalRef = useRef(null)

    useEffect(() => {
        const pollStatus = async () => {
            try {
                const response = await fetch(`/api/status/${taskId}`)
                if (!response.ok) {
                    throw new Error('Failed to fetch status')
                }

                const data = await response.json()
                onStatusUpdate(data)

                // Stop polling when completed or failed
                if (data.status === 'completed' || data.status === 'failed') {
                    if (intervalRef.current) {
                        clearInterval(intervalRef.current)
                    }
                }
            } catch (err) {
                console.error('Status poll error:', err)
            }
        }

        // Initial poll
        pollStatus()

        // Poll every 2 seconds
        intervalRef.current = setInterval(pollStatus, 2000)

        return () => {
            if (intervalRef.current) {
                clearInterval(intervalRef.current)
            }
        }
    }, [taskId, onStatusUpdate])

    return (
        <div className="card">
            <h2 className="card__title">Processing Video</h2>

            <div className="progress">
                <div className="progress__bar">
                    <div
                        className="progress__fill animate-pulse"
                        style={{ width: '60%' }}
                    />
                </div>
                <div className="progress__text">
                    <span className="progress__status">
                        <span className="loader" style={{ marginRight: '0.5rem' }}></span>
                        Analyzing video clips...
                    </span>
                    <span className="status-badge status-badge--processing">
                        Processing
                    </span>
                </div>
            </div>

            <div style={{
                textAlign: 'center',
                color: 'var(--text-secondary)',
                marginTop: '1rem'
            }}>
                <p>This may take a few minutes depending on video length.</p>
                <p style={{ fontSize: '0.85rem', marginTop: '0.5rem', color: 'var(--text-muted)' }}>
                    Task ID: {taskId}
                </p>
            </div>
        </div>
    )
}

export default ProgressTracker
