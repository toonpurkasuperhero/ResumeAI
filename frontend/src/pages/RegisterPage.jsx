import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { FileText, Loader2 } from 'lucide-react'
import { authApi } from '../lib/api'
import { useAuthStore } from '../lib/store'

export default function RegisterPage() {
  const navigate = useNavigate()
  const { login } = useAuthStore()
  const [form, setForm] = useState({ email: '', password: '', full_name: '' })

  const registerMutation = useMutation({
    mutationFn: () => authApi.register(form),
    onSuccess: ({ data }) => {
      login(data.access_token, data.refresh_token, data.user)
      toast.success('Account created! Welcome to ResumeAI 🎉')
      navigate('/dashboard')
    },
    onError: (err) => toast.error(err.response?.data?.detail || 'Registration failed'),
  })

  return (
    <div className="min-h-screen flex items-center justify-center p-6">
      <div className="w-full max-w-md animate-slide-up">
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2 mb-6">
            <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-brand-500 to-violet-600 flex items-center justify-center">
              <FileText size={18} className="text-white" />
            </div>
            <span className="font-bold text-white text-xl">ResumeAI</span>
          </Link>
          <h1 className="text-2xl font-bold text-white">Create your account</h1>
          <p className="text-slate-400 mt-2 text-sm">3 free analyses per month, no credit card required</p>
        </div>

        <div className="card">
          <form onSubmit={(e) => { e.preventDefault(); registerMutation.mutate() }} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5">Full name</label>
              <input id="register-name" type="text" className="input" placeholder="Jane Smith"
                value={form.full_name}
                onChange={(e) => setForm((p) => ({ ...p, full_name: e.target.value }))} />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5">Email</label>
              <input id="register-email" type="email" className="input" placeholder="you@example.com"
                value={form.email}
                onChange={(e) => setForm((p) => ({ ...p, email: e.target.value }))} required />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5">Password</label>
              <input id="register-password" type="password" className="input" placeholder="Min 8 chars, 1 uppercase, 1 digit"
                value={form.password}
                onChange={(e) => setForm((p) => ({ ...p, password: e.target.value }))} required />
            </div>
            <button id="register-submit" type="submit" disabled={registerMutation.isPending}
              className="btn-primary w-full justify-center py-3">
              {registerMutation.isPending ? <Loader2 size={18} className="animate-spin" /> : 'Create free account'}
            </button>
          </form>
          <div className="mt-6 pt-6 border-t border-slate-800 text-center">
            <p className="text-slate-400 text-sm">
              Already have an account?{' '}
              <Link to="/login" className="text-brand-400 hover:text-brand-300 font-medium">Sign in</Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
