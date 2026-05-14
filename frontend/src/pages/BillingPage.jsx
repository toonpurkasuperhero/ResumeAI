import { useQuery, useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { CreditCard, Zap, Building2, CheckCircle, Loader2 } from 'lucide-react'
import { billingApi } from '../lib/api'

const plans = [
  {
    id: 'free', name: 'Free', price: '$0', period: '/month',
    features: ['3 analyses/month', 'Match score', 'Gap analysis', 'Keyword gaps'],
    cta: 'Current plan', disabled: true, icon: Zap,
  },
  {
    id: 'pro', name: 'Pro', price: '$19', period: '/month',
    features: ['50 analyses/month', 'AI rewrite suggestions', '1 GB file storage', 'Priority support'],
    cta: 'Upgrade to Pro', highlight: true, icon: CreditCard,
  },
  {
    id: 'enterprise', name: 'Enterprise', price: '$79', period: '/month',
    features: ['Unlimited analyses', 'Bulk upload', 'API access', 'Dedicated support'],
    cta: 'Upgrade to Enterprise', icon: Building2,
  },
]

export default function BillingPage() {
  const { data: usage, isLoading } = useQuery({
    queryKey: ['usage'],
    queryFn: () => billingApi.usage().then(r => r.data),
  })

  const checkoutMutation = useMutation({
    mutationFn: (plan) => billingApi.checkout(plan).then(r => r.data),
    onSuccess: (data) => { window.location.href = data.checkout_url },
    onError: (err) => toast.error(err.response?.data?.detail || 'Failed to create checkout session'),
  })

  const portalMutation = useMutation({
    mutationFn: () => billingApi.portal().then(r => r.data),
    onSuccess: (data) => { window.location.href = data.portal_url },
    onError: () => toast.error('No active subscription to manage'),
  })

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 animate-fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white">Billing & Plans</h1>
        <p className="text-slate-400 mt-1">Manage your subscription and usage.</p>
      </div>

      {/* Current usage */}
      {usage && (
        <div className="card mb-8">
          <h2 className="text-white font-semibold mb-4">Current Usage</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              { label: 'Plan', value: usage.plan.charAt(0).toUpperCase() + usage.plan.slice(1) },
              { label: 'Analyses Used', value: `${usage.analyses_used} / ${usage.analyses_limit === 999999 ? '∞' : usage.analyses_limit}` },
              { label: 'Storage Used', value: `${(usage.storage_used_bytes / 1024 / 1024).toFixed(1)} MB` },
              { label: 'Remaining', value: usage.analyses_remaining === 999999 ? '∞' : usage.analyses_remaining },
            ].map((stat) => (
              <div key={stat.label} className="bg-slate-800/50 rounded-xl p-4">
                <p className="text-slate-500 text-xs uppercase tracking-wide mb-1">{stat.label}</p>
                <p className="text-white font-bold text-xl">{stat.value}</p>
              </div>
            ))}
          </div>
          {usage.plan !== 'free' && (
            <button id="manage-subscription" onClick={() => portalMutation.mutate()}
              disabled={portalMutation.isPending}
              className="btn-secondary mt-4">
              {portalMutation.isPending ? <Loader2 size={16} className="animate-spin" /> : 'Manage subscription →'}
            </button>
          )}
        </div>
      )}

      {/* Plans */}
      <div className="grid md:grid-cols-3 gap-6">
        {plans.map((plan) => {
          const isCurrent = usage?.plan === plan.id
          return (
            <div key={plan.id}
              className={`card flex flex-col relative ${plan.highlight ? 'border-brand-700 ring-1 ring-brand-700/50' : ''}`}>
              {plan.highlight && (
                <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-4 py-1 rounded-full bg-brand-600 text-white text-xs font-semibold whitespace-nowrap">
                  Most popular
                </div>
              )}
              <div className="mb-6">
                <div className="flex items-center gap-2 mb-3">
                  <plan.icon size={18} className={plan.highlight ? 'text-brand-400' : 'text-slate-400'} />
                  <span className="text-white font-medium">{plan.name}</span>
                </div>
                <div className="flex items-baseline gap-1">
                  <span className="text-4xl font-bold text-white">{plan.price}</span>
                  <span className="text-slate-500 text-sm">{plan.period}</span>
                </div>
              </div>
              <ul className="space-y-3 mb-8 flex-1">
                {plan.features.map((f) => (
                  <li key={f} className="flex items-center gap-2 text-sm text-slate-300">
                    <CheckCircle size={14} className="text-brand-500 flex-shrink-0" />
                    {f}
                  </li>
                ))}
              </ul>
              <button
                id={`plan-cta-${plan.id}`}
                onClick={() => !plan.disabled && !isCurrent && checkoutMutation.mutate(plan.id)}
                disabled={plan.disabled || isCurrent || checkoutMutation.isPending}
                className={`${plan.highlight ? 'btn-primary' : 'btn-secondary'} justify-center disabled:opacity-50 disabled:cursor-default`}
              >
                {isCurrent ? 'Current plan ✓' : checkoutMutation.isPending ? <Loader2 size={16} className="animate-spin" /> : plan.cta}
              </button>
            </div>
          )
        })}
      </div>
    </div>
  )
}
