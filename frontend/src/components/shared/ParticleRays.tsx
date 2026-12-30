'use client';

import React, { useEffect, useRef } from 'react';

export interface ParticleRaysProps {
  /** Base glow color for light rays */
  color?: string;
  /** Primary particle color */
  particleColor?: string;
  /** Base direction angle in degrees (0 = sweeping across from top-left) */
  angle?: number;
  /** Fan spread multiplier (0.2 to 2) */
  spread?: number;
  /** Target density (capped smoothly for 60fps Canvas2D rendering) */
  particleCount?: number;
  /** Sparkle twinkle intensity (0 to 1) */
  sparkle?: number;
  /** Subtle ripple wave movement intensity (0 to 2) */
  rippleStrength?: number;
  /** Smooth fade-in on mount */
  intro?: boolean;
  className?: string;
}

interface Particle {
  x: number;
  y: number;
  speed: number;
  size: number;
  alpha: number;
  phase: number;
  rayOffset: number;
}

export function ParticleRays({
  color = '#ff4d3d',
  particleColor = '#ff9270',
  angle = 0,
  spread = 1,
  particleCount = 16500,
  sparkle = 1,
  rippleStrength = 1,
  intro = true,
  className = '',
}: ParticleRaysProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

    let animId = 0;
    let width = 0;
    let height = 0;
    let dpr = 1;
    let particles: Particle[] = [];
    const renderCount = Math.min(220, Math.max(40, Math.round(particleCount / 100)));
    const startTime = performance.now();

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      width = Math.max(1, rect.width);
      height = Math.max(1, rect.height);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      particles = Array.from({ length: renderCount }, () => ({
        x: Math.random() * width,
        y: Math.random() * height,
        speed: 0.15 + Math.random() * 0.45,
        size: 0.8 + Math.random() * 1.8,
        alpha: 0.25 + Math.random() * 0.65,
        phase: Math.random() * Math.PI * 2,
        rayOffset: (Math.random() - 0.5) * 2 * spread,
      }));
    };

    const drawFrame = (now: number) => {
      const t = (now - startTime) / 1000;
      const fadeIn = intro && !prefersReduced ? Math.min(1, t / 1.2) : 1;

      ctx.clearRect(0, 0, width, height);
      ctx.save();
      ctx.globalAlpha = fadeIn;

      // Soft angled volumetric ray wash
      const rad = (angle * Math.PI) / 180;
      const rayGrad = ctx.createLinearGradient(
        0,
        0,
        width * Math.cos(rad) || width,
        height * (0.6 + 0.4 * spread)
      );
      rayGrad.addColorStop(0, `${color}38`);
      rayGrad.addColorStop(0.45, `${color}14`);
      rayGrad.addColorStop(1, 'transparent');
      ctx.fillStyle = rayGrad;
      ctx.fillRect(0, 0, width, height);

      // Subtle diagonal beams
      const beamCount = 4;
      for (let i = 0; i < beamCount; i++) {
        const bx = (width / beamCount) * i + Math.sin(t * 0.25 + i) * 24 * rippleStrength;
        const beamW = 80 + 50 * spread;
        const grad = ctx.createLinearGradient(bx, 0, bx + 120 * Math.max(0.4, spread), height);
        grad.addColorStop(0, `${color}22`);
        grad.addColorStop(0.6, `${particleColor}0a`);
        grad.addColorStop(1, 'transparent');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(bx, 0);
        ctx.lineTo(bx + beamW, 0);
        ctx.lineTo(bx + beamW + 140 * Math.max(0.4, spread), height);
        ctx.lineTo(bx + 140 * Math.max(0.4, spread), height);
        ctx.closePath();
        ctx.fill();
      }

      // Drifting sparkling particles
      ctx.fillStyle = particleColor;
      for (const p of particles) {
        if (!prefersReduced) {
          p.x += p.speed * (0.9 + 0.1 * Math.cos(rad));
          p.y += Math.sin(t * 0.8 + p.phase) * 0.25 * rippleStrength + p.rayOffset * 0.08;
          if (p.x > width + 10) p.x = -10;
          if (p.y > height + 10) p.y = -10;
          if (p.y < -10) p.y = height + 10;
        }
        const twinkle =
          sparkle > 0 ? 0.55 + 0.45 * Math.sin(t * 2.2 + p.phase) * sparkle : 1;
        ctx.globalAlpha = Math.max(0, Math.min(1, p.alpha * twinkle * fadeIn));
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.restore();

      if (!prefersReduced) {
        animId = window.requestAnimationFrame(drawFrame);
      }
    };

    resize();
    drawFrame(performance.now());
    const ro = new ResizeObserver(resize);
    ro.observe(canvas);

    return () => {
      window.cancelAnimationFrame(animId);
      ro.disconnect();
    };
  }, [color, particleColor, angle, spread, particleCount, sparkle, rippleStrength, intro]);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className={`pointer-events-none block h-full w-full ${className}`}
    />
  );
}

export default ParticleRays;
