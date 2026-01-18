import { useState, useCallback } from 'react'
import VideoUpload from './components/VideoUpload'
import ProgressTracker from './components/ProgressTracker'
import ResultsDisplay from './components/ResultsDisplay'

function App() {
    const [taskId, setTaskId] = useState(null)
    const [status, setStatus] = useState(null)
    const [error, setError] = useState(null)

    const handleUploadComplete = useCallback((newTaskId) => {
        setTaskId(newTaskId)
        setError(null)
    }, [])

    const handleStatusUpdate = useCallback((newStatus) => {
        setStatus(newStatus)
        if (newStatus?.status === 'failed') {
            setError(newStatus.error || 'Processing failed')
        }
    }, [])

    const handleReset = useCallback(() => {
        setTaskId(null)
        setStatus(null)
        setError(null)
    }, [])

    const isProcessing = taskId && status?.status === 'processing'
    const isCompleted = status?.status === 'completed'

    return (
        <div className="app">
            <header className="header">
                <h1 className="header__logo">Videotto</h1>
                <p className="header__tagline">AI-Powered Video Clip Selection</p>
            </header>

            <main>
                {/* Upload Section */}
                {!taskId && (
                    <VideoUpload
                        onUploadComplete={handleUploadComplete}
                        onError={setError}
                    />
                )}

                {/* Error Display */}
                {error && (
                    <div className="error-message" style={{ marginTop: '1rem' }}>
                        <span>Error:</span>
                        <span>{error}</span>
                    </div>
                )}

                {/* Processing Progress */}
                {isProcessing && (
                    <ProgressTracker
                        taskId={taskId}
                        onStatusUpdate={handleStatusUpdate}
                    />
                )}

                {/* Results Display */}
                {isCompleted && status?.clips && (
                    <ResultsDisplay
                        clips={status.clips}
                        onReset={handleReset}
                    />
                )}
            </main>
        </div>
    )
}

export default App
