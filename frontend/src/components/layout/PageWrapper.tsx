import React from 'react';

interface PageWrapperProps {
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
  action?: React.ReactNode;
}

export function PageWrapper({ children, title, subtitle, action }: PageWrapperProps) {
  return (
    <div className="flex-1 overflow-y-auto px-8 py-7 space-y-6">
      {(title || action) && (
        <div className="flex items-center justify-between gap-4 pb-2">
          <div>
            {title && (
              <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
                {title}
              </h1>
            )}
            {subtitle && <p className="text-sm text-slate-400 mt-1">{subtitle}</p>}
          </div>
          {action && <div className="shrink-0">{action}</div>}
        </div>
      )}
      {children}
    </div>
  );
}
