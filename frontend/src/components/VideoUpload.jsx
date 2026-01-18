import { useState, useRef } from 'react'

function VideoUpload({ onUploadComplete, onError }) {
    const [isDragging, setIsDragging] = useState(false)
    const [selectedFile, setSelectedFile] = useState(null)
    const [isUploading, setIsUploading] = useState(false)
    const fileInputRef = useRef(null)

    const handleDragOver = (e) => {
        e.preventDefault()
        setIsDragging(true)
    }

    const handleDragLeave = (e) => {
        e.preventDefault()
        setIsDragging(false)
    }

    const handleDrop = (e) => {
        e.preventDefault()
        setIsDragging(false)

        const files = e.dataTransfer.files
        if (files.length > 0) {
            handleFileSelect(files[0])
        }
    }

    const handleFileSelect = (file) => {
        const allowedTypes = ['video/mp4', 'video/quicktime', 'video/x-msvideo', 'video/webm', 'video/x-matroska']

        if (!allowedTypes.includes(file.type) && !file.name.match(/\.(mp4|mov|avi|webm|mkv)$/i)) {
            onError('Please select a valid video file (MP4, MOV, AVI, WebM, MKV)')
            return
        }

        setSelectedFile(file)
        onError(null)
    }

    const handleInputChange = (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0])
        }
    }

    const handleUpload = async () => {
        if (!selectedFile) return

        setIsUploading(true)
        onError(null)

        try {
            const formData = new FormData()
            formData.append('file', selectedFile)

            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData,
            })

            if (!response.ok) {
                const error = await response.json()
                throw new Error(error.detail || 'Upload failed')
            }

            const data = await response.json()
            onUploadComplete(data.task_id)
        } catch (err) {
            onError(err.message || 'Failed to upload video')
        } finally {
            setIsUploading(false)
        }
    }

    const handleRemoveFile = () => {
        setSelectedFile(null)
        if (fileInputRef.current) {
            fileInputRef.current.value = ''
        }
    }

    const formatFileSize = (bytes) => {
        if (bytes < 1024) return bytes + ' B'
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
        return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
    }

    return (
        <div className="card">
            <h2 className="card__title">Upload Video</h2>

            <div
                className={`upload-zone ${isDragging ? 'upload-zone--active' : ''}`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
            >
                <div className="upload-zone__icon">video_file</div>
                <p className="upload-zone__text">
                    <strong>Click to upload</strong> or drag and drop
                </p>
                <p className="upload-zone__formats">
                    MP4, MOV, AVI, WebM, MKV up to 500MB
                </p>
                <input
                    ref={fileInputRef}
                    type="file"
                    accept="video/*"
                    onChange={handleInputChange}
                />
            </div>

            {selectedFile && (
                <div className="file-info">
                    <div className="file-info__name">
                        <span>file_present</span>
                        <span>{selectedFile.name}</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                        <span className="file-info__size">
                            {formatFileSize(selectedFile.size)}
                        </span>
                        <button
                            className="file-info__remove"
                            onClick={(e) => {
                                e.stopPropagation()
                                handleRemoveFile()
                            }}
                            title="Remove file"
                        >
                            x
                        </button>
                    </div>
                </div>
            )}

            {selectedFile && (
                <div style={{ marginTop: '1.5rem', textAlign: 'center' }}>
                    <button
                        className="btn btn--primary"
                        onClick={handleUpload}
                        disabled={isUploading}
                    >
                        {isUploading ? (
                            <>
                                <span className="loader"></span>
                                Uploading...
                            </>
                        ) : (
                            <>
                                <span>play_arrow</span>
                                Analyze Video
                            </>
                        )}
                    </button>
                </div>
            )}
        </div>
    )
}

export default VideoUpload
