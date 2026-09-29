import { useEffect, useRef } from "react";
import { ArrowRight, CloudLightning, Compass, Globe2, Radio, ShieldAlert } from "lucide-react";

interface CinematicLandingProps {
  onEnter: () => void;
}

export function CinematicLanding({ onEnter }: CinematicLandingProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animationFrameId: number;
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const handleResize = () => {
      if (!canvas) return;
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    };
    window.addEventListener("resize", handleResize);

    // Particle system simulating subtle atmospheric vortex rotation on light canvas
    const particleCount = 140;
    const particles: Array<{
      angle: number;
      radius: number;
      speed: number;
      size: number;
      alpha: number;
      arm: number;
    }> = [];

    const numArms = 3;
    for (let i = 0; i < particleCount; i++) {
      const arm = i % numArms;
      const baseRadius = Math.random() * (Math.min(width, height) * 0.44) + 30;
      particles.push({
        angle: (arm * (Math.PI * 2 / numArms)) + (baseRadius * 0.008) + (Math.random() * 0.4),
        radius: baseRadius,
        speed: 0.002 + (100 / (baseRadius + 50)) * 0.0015,
        size: Math.random() * 2 + 1,
        alpha: Math.random() * 0.35 + 0.15,
        arm,
      });
    }

    let radarAngle = 0;

    const render = () => {
      ctx.fillStyle = "rgba(245, 247, 250, 0.25)"; // light trail fade
      ctx.fillRect(0, 0, width, height);

      const centerX = width / 2;
      const centerY = height / 2;

      // Draw subtle concentric range rings
      ctx.strokeStyle = "rgba(203, 213, 225, 0.45)";
      ctx.lineWidth = 1;
      const maxR = Math.min(width, height) * 0.44;
      for (let r = 80; r <= maxR; r += 90) {
        ctx.beginPath();
        ctx.arc(centerX, centerY, r, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Draw subtle radar sweep
      radarAngle += 0.012;
      const radarGrad = ctx.createRadialGradient(centerX, centerY, 10, centerX, centerY, maxR);
      radarGrad.addColorStop(0, "rgba(37, 99, 235, 0.06)");
      radarGrad.addColorStop(1, "rgba(37, 99, 235, 0.0)");

      ctx.save();
      ctx.beginPath();
      ctx.moveTo(centerX, centerY);
      ctx.arc(centerX, centerY, maxR, radarAngle - 0.25, radarAngle);
      ctx.closePath();
      ctx.fillStyle = radarGrad;
      ctx.fill();
      ctx.restore();

      // Draw rotating cyclonic vortex particles in clean solid blue and subtle red
      for (const p of particles) {
        p.angle += p.speed;
        p.radius -= 0.08;
        if (p.radius < 25) {
          p.radius = Math.min(width, height) * 0.44;
          p.angle = (p.arm * (Math.PI * 2 / numArms)) + Math.random() * 0.5;
        }

        const x = centerX + Math.cos(p.angle) * p.radius;
        const y = centerY + Math.sin(p.angle) * (p.radius * 0.72);

        ctx.beginPath();
        ctx.arc(x, y, p.size, 0, Math.PI * 2);
        ctx.fillStyle = p.radius < 90
          ? `rgba(220, 38, 38, ${p.alpha * 0.7})` // inner core
          : `rgba(37, 99, 235, ${p.alpha * 0.6})`; // outer convection
        ctx.fill();
      }

      // Eye of the cyclone indicator
      ctx.beginPath();
      ctx.arc(centerX, centerY, 16, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(220, 38, 38, 0.4)";
      ctx.lineWidth = 1.5;
      ctx.stroke();

      animationFrameId = requestAnimationFrame(render);
    };

    render();

    return () => {
      window.removeEventListener("resize", handleResize);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return (
    <div className="relative flex min-h-screen w-full flex-col items-center justify-between overflow-hidden bg-[#F5F7FA] text-[#172033] font-sans">
      {/* Dynamic atmospheric vortex canvas */}
      <canvas ref={canvasRef} className="pointer-events-none absolute inset-0 z-0 h-full w-full opacity-80" />

      {/* Top Banner */}
      <header className="relative z-10 flex w-full items-center justify-between border-b border-[#E2E8F0] bg-white/90 px-6 py-4 backdrop-blur-sm shadow-xs">
        <div className="flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-lg border border-blue-200 bg-blue-50 text-[#2563EB]">
            <CloudLightning className="h-5 w-5" />
          </div>
          <div>
            <div className="text-base font-bold tracking-tight text-[#172033]">
              Cyclo<span className="text-[#2563EB]">Gen</span>
            </div>
            <div className="font-mono text-[10px] uppercase tracking-wider text-[#64748B]">
              Intelligent Cyclone Analytics &amp; Forecasting
            </div>
          </div>
        </div>

        <div className="hidden items-center gap-2 font-mono text-xs sm:flex text-[#64748B]">
          <span className="rounded-md border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-1 font-semibold text-[#172033]">
            NORTH INDIAN OCEAN
          </span>
          <span className="text-[#CBD5E1]">/</span>
          <span className="rounded-md border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-1 font-semibold text-[#172033]">
            BAY OF BENGAL
          </span>
        </div>
      </header>

      {/* Center Content */}
      <main className="relative z-10 my-auto flex max-w-4xl flex-col items-center px-6 text-center">
        {/* Badges strip */}
        <div className="mb-6 flex flex-wrap items-center justify-center gap-2 text-xs font-medium">
          <span className="rounded-full border border-blue-200 bg-blue-50 px-3 py-1 text-[#2563EB]">
            IBTrACS · ERA5 · INSAT-3D
          </span>
          <span className="rounded-full border border-[#E2E8F0] bg-white px-3 py-1 text-[#475569] shadow-2xs">
            Research-Grade Multimodal Architecture
          </span>
          <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-[#16A34A] font-semibold">
            Analysis Mode
          </span>
        </div>

        {/* Hero Title */}
        <h1 className="text-4xl font-extrabold uppercase tracking-tight text-[#172033] sm:text-6xl md:text-7xl leading-tight">
          Cyclo<span className="text-[#2563EB]">Gen</span>
        </h1>

        {/* Subtitle */}
        <p className="mt-4 font-mono text-xs uppercase tracking-wider text-[#2563EB] sm:text-sm md:text-base font-semibold">
          Intelligent Tropical Cyclone Analytics &amp; Forecasting
        </p>

        {/* Mission Statement */}
        <p className="mt-3 max-w-2xl text-sm text-[#64748B] sm:text-base leading-relaxed">
          A multimodal research platform for analyzing cyclone evolution using historical track observations,
          atmospheric data, and satellite observations.
        </p>

        {/* Primary Action Button */}
        <div className="mt-8 flex flex-col items-center gap-3">
          <button
            onClick={onEnter}
            type="button"
            className="group flex items-center gap-3 rounded-lg bg-[#2563EB] px-8 py-3.5 text-sm font-semibold text-white shadow-sm hover:bg-blue-700 active:scale-98 transition-all"
          >
            <span>ENTER CYCLOGEN PLATFORM</span>
            <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
          </button>

          <span className="font-mono text-xs text-[#64748B]">
            Launch operational analysis workspace
          </span>
        </div>

        {/* Bottom 4 Info Cards */}
        <div className="mt-12 grid grid-cols-2 gap-3 sm:grid-cols-4 sm:gap-4 text-left w-full">
          <div className="rounded-xl border border-[#E2E8F0] bg-white/95 p-4 shadow-xs">
            <div className="text-[10px] text-[#64748B] uppercase font-semibold">Data Sources</div>
            <div className="mt-1 text-sm font-bold text-[#2563EB]">IBTrACS · ERA5 · INSAT-3D</div>
          </div>
          <div className="rounded-xl border border-[#E2E8F0] bg-white/95 p-4 shadow-xs">
            <div className="text-[10px] text-[#64748B] uppercase font-semibold">Analytics</div>
            <div className="mt-1 text-sm font-bold text-[#172033]">Track · Intensity · Weather</div>
          </div>
          <div className="rounded-xl border border-[#E2E8F0] bg-white/95 p-4 shadow-xs">
            <div className="text-[10px] text-[#64748B] uppercase font-semibold">AI Architecture</div>
            <div className="mt-1 text-sm font-bold text-[#2563EB]">CycloGen Baseline (Loaded)</div>
          </div>
          <div className="rounded-xl border border-[#E2E8F0] bg-white/95 p-4 shadow-xs">
            <div className="text-[10px] text-[#64748B] uppercase font-semibold">System State</div>
            <div className="mt-1 flex items-center gap-1.5 text-sm font-bold text-[#16A34A]">
              <span className="h-2 w-2 rounded-full bg-[#16A34A]" />
              Analysis Mode
            </div>
          </div>
        </div>
      </main>

      {/* Bottom Telemetry Footer */}
      <footer className="relative z-10 flex w-full items-center justify-between border-t border-[#E2E8F0] bg-white/90 px-6 py-3 font-mono text-xs text-[#64748B] shadow-2xs">
        <div className="flex items-center gap-4">
          <span>LAT 15.00°N · LON 86.60°E</span>
          <span className="hidden sm:inline">BASIN: NORTH INDIAN OCEAN</span>
        </div>
        <div className="flex items-center gap-2 text-[#2563EB] font-medium">
          <Compass className="h-4 w-4" />
          <span>OPERATIONAL ANALYSIS ENVIRONMENT</span>
        </div>
      </footer>
    </div>
  );
}
