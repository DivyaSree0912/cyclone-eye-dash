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

    // Particle system simulating cyclonic vortex rotation
    const particleCount = 180;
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
      const baseRadius = Math.random() * (Math.min(width, height) * 0.46) + 30;
      particles.push({
        angle: (arm * (Math.PI * 2 / numArms)) + (baseRadius * 0.008) + (Math.random() * 0.4),
        radius: baseRadius,
        speed: 0.003 + (120 / (baseRadius + 40)) * 0.002, // inner rotates faster
        size: Math.random() * 2.2 + 0.8,
        alpha: Math.random() * 0.6 + 0.25,
        arm,
      });
    }

    let radarAngle = 0;

    const render = () => {
      ctx.fillStyle = "rgba(7, 13, 22, 0.22)"; // gradual dark trail
      ctx.fillRect(0, 0, width, height);

      const centerX = width / 2;
      const centerY = height / 2;

      // Draw subtle concentric radar rings
      ctx.strokeStyle = "rgba(42, 85, 120, 0.16)";
      ctx.lineWidth = 1;
      const maxR = Math.min(width, height) * 0.44;
      for (let r = 80; r <= maxR; r += 90) {
        ctx.beginPath();
        ctx.arc(centerX, centerY, r, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Draw sweeping radar beam
      radarAngle += 0.015;
      const radarGrad = ctx.createRadialGradient(centerX, centerY, 10, centerX, centerY, maxR);
      radarGrad.addColorStop(0, "rgba(56, 189, 248, 0.08)");
      radarGrad.addColorStop(1, "rgba(14, 165, 233, 0.0)");

      ctx.save();
      ctx.beginPath();
      ctx.moveTo(centerX, centerY);
      ctx.arc(centerX, centerY, maxR, radarAngle - 0.28, radarAngle);
      ctx.closePath();
      ctx.fillStyle = radarGrad;
      ctx.fill();
      ctx.restore();

      // Draw rotating cyclonic cloud vortex particles
      for (const p of particles) {
        p.angle += p.speed;
        // Inward spiral motion
        p.radius -= 0.12;
        if (p.radius < 25) {
          p.radius = Math.min(width, height) * 0.44;
          p.angle = (p.arm * (Math.PI * 2 / numArms)) + Math.random() * 0.5;
        }

        const x = centerX + Math.cos(p.angle) * p.radius;
        const y = centerY + Math.sin(p.angle) * (p.radius * 0.72); // slightly elliptical for 3D perspective

        // Draw particle with glow
        ctx.beginPath();
        ctx.arc(x, y, p.size, 0, Math.PI * 2);
        ctx.fillStyle = p.radius < 90
          ? `rgba(239, 68, 68, ${p.alpha})` // eye core intensity (red)
          : `rgba(56, 189, 248, ${p.alpha * 0.8})`; // outer convection (cyan)
        ctx.fill();
      }

      // Eye of the cyclone indicator
      ctx.beginPath();
      ctx.arc(centerX, centerY, 18, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(239, 68, 68, 0.6)";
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
    <div className="relative flex min-h-screen w-full flex-col items-center justify-between overflow-hidden bg-[#050B14] text-foreground">
      {/* Dynamic atmospheric vortex canvas */}
      <canvas ref={canvasRef} className="pointer-events-none absolute inset-0 z-0 h-full w-full opacity-90" />

      {/* Lat/Lon Cyber grid overlay */}
      <div
        className="pointer-events-none absolute inset-0 z-0 opacity-15"
        style={{
          backgroundImage:
            "linear-gradient(rgba(56, 189, 248, 0.2) 1px, transparent 1px), linear-gradient(90deg, rgba(56, 189, 248, 0.2) 1px, transparent 1px)",
          backgroundSize: "80px 80px",
        }}
        aria-hidden
      />

      {/* Atmospheric vignette */}
      <div className="pointer-events-none absolute inset-0 z-0 bg-[radial-gradient(circle_at_center,transparent_35%,rgba(3,7,14,0.85)_100%)]" />

      {/* Top Banner */}
      <header className="relative z-10 flex w-full items-center justify-between border-b border-cyan/15 bg-[#07111E]/70 px-6 py-4 backdrop-blur-md">
        <div className="flex items-center gap-3">
          <div className="grid h-9 w-9 place-items-center border border-cyan/40 bg-cyan/10">
            <CloudLightning className="h-4 w-4 text-cyan" />
          </div>
          <div>
            <div className="font-mono text-[9px] uppercase tracking-[0.25em] text-cyan">
              Ministry of Earth Sciences · Government of India
            </div>
            <div className="font-display text-sm font-semibold tracking-wider text-foreground">
              NATIONAL CYCLONE DISASTER MANAGEMENT INITIATIVE
            </div>
          </div>
        </div>

        <div className="hidden items-center gap-6 font-mono text-[11px] sm:flex">
          <div className="flex items-center gap-2 text-muted-foreground">
            <Radio className="h-3.5 w-3.5 text-status animate-pulse" />
            <span>RADAR COMPOSITE: ACTIVE</span>
          </div>
          <div className="border-l border-border/60 pl-4 text-muted-foreground">
            BAY OF BENGAL · NIO BASIN
          </div>
        </div>
      </header>

      {/* Center Cinematic Content */}
      <main className="relative z-10 my-auto flex max-w-4xl flex-col items-center px-6 text-center">
        {/* Tactical Crosshair / Badge */}
        <div className="mb-6 inline-flex items-center gap-2.5 border border-cyan/30 bg-cyan/8 px-4 py-1.5 font-mono text-[11px] uppercase tracking-[0.22em] text-cyan backdrop-blur-sm">
          <span className="h-1.5 w-1.5 rounded-full bg-cyan animate-ping" />
          SIH26070 · Operational Meteorological AI
        </div>

        {/* Hero Title */}
        <h1 className="font-display text-4xl font-bold uppercase tracking-[0.14em] text-foreground sm:text-6xl md:text-7xl">
          MoES Cyclone <span className="text-cyan">AI Predictor</span>
        </h1>

        {/* Subtitle */}
        <p className="mt-4 font-mono text-sm uppercase tracking-[0.28em] text-cyan/90 sm:text-base md:text-lg">
          AI-Powered Tropical Cyclone Intelligence
        </p>

        {/* Mission Statement */}
        <p className="mt-3 max-w-2xl font-sans text-sm text-muted-foreground/90 sm:text-base">
          Multi-source satellite and weather data integration (IBTrACS, ERA5, INSAT-3D) for real-time trajectory forecasting,
          intensity classification, and early disaster preparedness.
        </p>

        {/* Primary Action Button */}
        <div className="mt-10 flex flex-col items-center gap-4">
          <button
            onClick={onEnter}
            type="button"
            className="group relative flex items-center gap-3 overflow-hidden border border-cyan/60 bg-cyan/15 px-8 py-4 font-mono text-xs uppercase tracking-[0.22em] text-cyan transition-all duration-300 hover:border-cyan hover:bg-cyan hover:text-black hover:shadow-[0_0_35px_rgba(56,189,248,0.55)] active:scale-95"
          >
            <span className="relative z-10 font-semibold">ENTER COMMAND CENTER</span>
            <ArrowRight className="relative z-10 h-4 w-4 transition-transform duration-300 group-hover:translate-x-1" />
            <div className="absolute inset-0 -translate-x-full bg-gradient-to-r from-transparent via-white/25 to-transparent transition-transform duration-700 group-hover:translate-x-full" />
          </button>

          <span className="font-mono text-[10px] uppercase tracking-[0.15em] text-muted-foreground">
            Click to launch full operational dashboard
          </span>
        </div>

        {/* Quick Highlights Bar */}
        <div className="mt-12 grid grid-cols-2 gap-3 sm:grid-cols-4 sm:gap-4 font-mono text-left">
          <div className="border border-border/40 bg-[#07111E]/75 p-3 backdrop-blur-sm">
            <div className="text-[10px] text-muted-foreground uppercase">Target Storm</div>
            <div className="mt-1 font-display text-sm font-semibold text-alert">SUPER CYCLONE AMPHAN</div>
          </div>
          <div className="border border-border/40 bg-[#07111E]/75 p-3 backdrop-blur-sm">
            <div className="text-[10px] text-muted-foreground uppercase">Peak Intensity</div>
            <div className="mt-1 font-display text-sm font-semibold text-foreground">213 KM/H · 925 hPa</div>
          </div>
          <div className="border border-border/40 bg-[#07111E]/75 p-3 backdrop-blur-sm">
            <div className="text-[10px] text-muted-foreground uppercase">Multi-Modal Inputs</div>
            <div className="mt-1 font-display text-sm font-semibold text-cyan">IBTrACS + ERA5 + INSAT-3D</div>
          </div>
          <div className="border border-border/40 bg-[#07111E]/75 p-3 backdrop-blur-sm">
            <div className="text-[10px] text-muted-foreground uppercase">System Status</div>
            <div className="mt-1 flex items-center gap-1.5 font-display text-sm font-semibold text-status">
              <span className="h-1.5 w-1.5 rounded-full bg-status animate-pulse" />
              AI PIPELINE READY
            </div>
          </div>
        </div>
      </main>

      {/* Bottom Telemetry Footer */}
      <footer className="relative z-10 flex w-full items-center justify-between border-t border-border/40 bg-[#07111E]/70 px-6 py-3 font-mono text-[10px] text-muted-foreground backdrop-blur-md">
        <div className="flex items-center gap-4">
          <span>LAT 15.00°N · LON 86.60°E</span>
          <span className="hidden sm:inline">BASIN: NORTH INDIAN OCEAN</span>
        </div>
        <div className="flex items-center gap-2">
          <ShieldAlert className="h-3.5 w-3.5 text-alert" />
          <span>PROTOTYPE MONITORING ENVIRONMENT</span>
        </div>
      </footer>
    </div>
  );
}
