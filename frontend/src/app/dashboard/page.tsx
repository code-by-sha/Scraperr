'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import api from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

interface Job {
  id: number
  keyword: string
  state: string | null
  district: string | null
  search_type: string
  status: string
  progress: number
  records_count: number
  export_url: string | null
  created_at: string
}

export default function DashboardPage() {
  const router = useRouter()
  const [user, setUser] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [jobs, setJobs] = useState<Job[]>([])
  const [showNewJobForm, setShowNewJobForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [formData, setFormData] = useState({
    keyword: '',
    state: '',
    district: '',
    search_type: 'quick',
    max_results: 100
  })

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const token = localStorage.getItem('access_token')
        if (!token) {
          router.push('/auth/login')
          return
        }

        const response = await api.get('/auth/me')
        setUser(response.data)
      } catch (error) {
        router.push('/auth/login')
      } finally {
        setLoading(false)
      }
    }

    fetchUser()
  }, [router])

  useEffect(() => {
    if (user) {
      fetchJobs()
      const interval = setInterval(fetchJobs, 5000) // Refresh every 5 seconds
      return () => clearInterval(interval)
    }
  }, [user])

  const fetchJobs = async () => {
    try {
      const response = await api.get('/jobs/')
      setJobs(response.data.jobs)
    } catch (error) {
      console.error('Failed to fetch jobs:', error)
    }
  }

  const handleCreateJob = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)

    try {
      await api.post('/jobs/', { ...formData, params: { max_results: formData.max_results } })
      setFormData({ keyword: '', state: '', district: '', search_type: 'quick', max_results: 100 })
      setShowNewJobForm(false)
      fetchJobs()
      
      // Refresh user credits
      const userResponse = await api.get('/auth/me')
      setUser(userResponse.data)
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to create job'
      alert(typeof errorMessage === 'string' ? errorMessage : JSON.stringify(errorMessage))
    } finally {
      setSubmitting(false)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status.toUpperCase()) {
      case 'PENDING': return 'bg-gray-100 text-gray-800'
      case 'QUEUED': return 'bg-yellow-100 text-yellow-800'
      case 'PROCESSING': return 'bg-blue-100 text-blue-800'
      case 'COMPLETED': return 'bg-green-100 text-green-800'
      case 'FAILED': return 'bg-red-100 text-red-800'
      case 'CANCELLED': return 'bg-orange-100 text-orange-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const handleExport = async (jobId: number, format: 'csv' | 'json' | 'excel') => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch(`http://localhost:8000/api/v1/export/${jobId}/${format}`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (!response.ok) {
        throw new Error('Export failed')
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      
      // Get job details for filename
      const job = jobs.find(j => j.id === jobId)
      const extension = format === 'excel' ? 'xlsx' : format
      const filename = `${job?.keyword.replace(/\s+/g, '_')}_${jobId}.${extension}`
      a.download = filename
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (error) {
      console.error('Export failed:', error)
      alert('Failed to export data. Please try again.')
    }
  }

  const handleCancelJob = async (jobId: number) => {
    if (!confirm('Are you sure you want to cancel this job?')) {
      return
    }

    try {
      const response = await api.post(`/jobs/${jobId}/cancel`)
      alert('Job cancelled successfully')
      fetchJobs() // Refresh the jobs list
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to cancel job'
      alert(typeof errorMessage === 'string' ? errorMessage : JSON.stringify(errorMessage))
    }
  }

  const handleDeleteJob = async (jobId: number) => {
    if (!confirm('Are you sure you want to delete this job? This cannot be undone.')) {
      return
    }

    try {
      await api.delete(`/jobs/${jobId}`)
      alert('Job deleted successfully')
      fetchJobs() // Refresh the jobs list
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to delete job'
      alert(typeof errorMessage === 'string' ? errorMessage : JSON.stringify(errorMessage))
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    router.push('/')
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">Google Maps Scraper</h1>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">{user?.email}</span>
            <button
              onClick={handleLogout}
              className="text-sm text-red-600 hover:text-red-800"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
        {/* Stats Cards */}
        <div className="grid md:grid-cols-4 gap-4">
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Credits</p>
              <p className="text-3xl font-bold text-blue-600">{user?.credits || 0}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Plan</p>
              <p className="text-2xl font-bold text-green-600 capitalize">{user?.plan || 'free'}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Total Jobs</p>
              <p className="text-3xl font-bold text-purple-600">{jobs.length}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Completed</p>
              <p className="text-3xl font-bold text-emerald-600">
                {jobs.filter(j => j.status.toLowerCase() === 'completed').length}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* New Job Button */}
        <div className="flex justify-between items-center">
          <h2 className="text-xl font-semibold">Scraping Jobs</h2>
          <Button onClick={() => setShowNewJobForm(!showNewJobForm)}>
            {showNewJobForm ? 'Cancel' : '+ New Scraping Job'}
          </Button>
        </div>

        {/* New Job Form */}
        {showNewJobForm && (
          <Card>
            <CardHeader>
              <CardTitle>Create New Scraping Job</CardTitle>
              <CardDescription>
                Start scraping Google Maps data for businesses
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleCreateJob} className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">
                      Keyword <span className="text-red-500">*</span>
                    </label>
                    <input
                      type="text"
                      required
                      placeholder="e.g., restaurants, hotels, gyms"
                      className="w-full px-3 py-2 border rounded-md"
                      value={formData.keyword}
                      onChange={(e) => setFormData({ ...formData, keyword: e.target.value })}
                    />
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm font-medium">Search Type</label>
                    <select
                      className="w-full px-3 py-2 border rounded-md"
                      value={formData.search_type}
                      onChange={(e) => setFormData({ ...formData, search_type: e.target.value })}
                    >
                      <option value="quick">Quick (Fast)</option>
                      <option value="bulk">Bulk (Detailed)</option>
                      <option value="category">Category Search</option>
                    </select>
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm font-medium">Max Results</label>
                    <select
                      className="w-full px-3 py-2 border rounded-md"
                      value={formData.max_results}
                      onChange={(e) => setFormData({ ...formData, max_results: parseInt(e.target.value) })}
                    >
                      <option value="50">50 Results</option>
                      <option value="100">100 Results</option>
                      <option value="250">250 Results</option>
                      <option value="500">500 Results</option>
                      <option value="1000">1000 Results</option>
                    </select>
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm font-medium">State (Optional)</label>
                    <input
                      type="text"
                      placeholder="e.g., California, Texas"
                      className="w-full px-3 py-2 border rounded-md"
                      value={formData.state}
                      onChange={(e) => setFormData({ ...formData, state: e.target.value })}
                    />
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm font-medium">District (Optional)</label>
                    <input
                      type="text"
                      placeholder="e.g., Los Angeles, Houston"
                      className="w-full px-3 py-2 border rounded-md"
                      value={formData.district}
                      onChange={(e) => setFormData({ ...formData, district: e.target.value })}
                    />
                  </div>
                </div>

                <div className="flex justify-end gap-2">
                  <Button
                    type="button"
                    onClick={() => setShowNewJobForm(false)}
                    className="bg-gray-300 text-gray-700 hover:bg-gray-400"
                  >
                    Cancel
                  </Button>
                  <Button type="submit" disabled={submitting}>
                    {submitting ? 'Creating...' : 'Start Scraping'}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        )}

        {/* Jobs List */}
        <Card>
          <CardHeader>
            <CardTitle>Your Scraping Jobs</CardTitle>
            <CardDescription>
              {jobs.length === 0 ? 'No jobs yet. Create your first scraping job!' : `${jobs.length} jobs found`}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {jobs.length === 0 ? (
              <div className="text-center py-12 text-gray-500">
                <p className="mb-4">📊 No scraping jobs yet</p>
                <p className="text-sm">Click "New Scraping Job" to get started!</p>
              </div>
            ) : (
              <div className="space-y-4">
                {jobs.map((job) => (
                  <div
                    key={job.id}
                    className="border rounded-lg p-4 hover:border-blue-300 transition-colors"
                  >
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <h3 className="font-semibold text-lg">{job.keyword}</h3>
                        <p className="text-sm text-gray-600">
                          {job.state && `${job.state}${job.district ? ', ' + job.district : ''}`}
                          {!job.state && 'No location specified'}
                        </p>
                      </div>
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(job.status)}`}>
                        {job.status}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm mt-4">
                      <div>
                        <p className="text-gray-500">Type</p>
                        <p className="font-medium">{job.search_type}</p>
                      </div>
                      <div>
                        <p className="text-gray-500">Records</p>
                        <p className="font-medium">{job.records_count}</p>
                      </div>
                      <div>
                        <p className="text-gray-500">Progress</p>
                        <p className="font-medium">{Math.round(job.progress)}%</p>
                      </div>
                      <div>
                        <p className="text-gray-500">Created</p>
                        <p className="font-medium">
                          {new Date(job.created_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>

                    {(job.status.toLowerCase() === 'processing' || job.status.toLowerCase() === 'queued') && (
                      <div className="mt-4">
                        <div className="flex justify-between items-center mb-1">
                          <span className="text-xs text-gray-600">Progress</span>
                          <span className="text-xs font-semibold text-blue-600">{Math.round(job.progress)}%</span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                          <div
                            className="bg-gradient-to-r from-blue-500 to-blue-600 h-3 rounded-full transition-all duration-500 animate-pulse"
                            style={{ width: `${job.progress || 0}%` }}
                          ></div>
                        </div>
                        <div className="mt-1 text-xs text-gray-500">
                          {job.records_count > 0 ? `${job.records_count} records found` : 'Initializing...'}
                        </div>
                      </div>
                    )}

                    {(job.status.toLowerCase() === 'queued' || job.status.toLowerCase() === 'processing') && (
                      <div className="mt-4 flex gap-2">
                        <Button
                          onClick={() => handleCancelJob(job.id)}
                          className="bg-red-600 hover:bg-red-700 text-white text-sm px-4 py-2"
                        >
                          🛑 Stop Job
                        </Button>
                      </div>
                    )}

                    {(job.status.toLowerCase() === 'cancelled' || job.status.toLowerCase() === 'failed') && (
                      <div className="mt-4">
                        <Button
                          onClick={() => handleDeleteJob(job.id)}
                          className="bg-gray-600 hover:bg-gray-700 text-white text-sm px-4 py-2"
                        >
                          🗑️ Delete Job
                        </Button>
                      </div>
                    )}

                    {job.status.toLowerCase() === 'completed' && job.records_count > 0 && (
                      <div className="mt-4 flex flex-wrap gap-2">
                        <Button
                          onClick={() => handleExport(job.id, 'csv')}
                          className="bg-green-600 hover:bg-green-700 text-white text-sm px-4 py-2"
                        >
                          📊 Export CSV
                        </Button>
                        <Button
                          onClick={() => handleExport(job.id, 'json')}
                          className="bg-blue-600 hover:bg-blue-700 text-white text-sm px-4 py-2"
                        >
                          📄 Export JSON
                        </Button>
                        <Button
                          onClick={() => handleExport(job.id, 'excel')}
                          className="bg-purple-600 hover:bg-purple-700 text-white text-sm px-4 py-2"
                        >
                          📑 Export Excel
                        </Button>
                      </div>
                    )}

                    {job.status.toLowerCase() === 'completed' && job.records_count === 0 && (
                      <div className="mt-4 text-sm text-gray-500">
                        No data scraped for this job
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </main>
    </div>
  )
}
