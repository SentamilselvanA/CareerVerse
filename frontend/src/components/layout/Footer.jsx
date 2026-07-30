import { Link } from "react-router-dom";
import { Sparkles, Code2, Share2, Link2 } from "lucide-react";

export function Footer() {
  return (
    <footer className="bg-[#0f172a] text-white">
      <div className="max-w-6xl mx-auto px-6 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-10">
          <div className="md:col-span-2">
            <div className="flex items-center gap-2.5 mb-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg gradient-primary">
                <Sparkles className="h-4 w-4 text-white" />
              </div>
              <span className="font-bold text-lg">CareerVerse</span>
            </div>
            <p className="text-sm text-[#94a3b8] leading-relaxed max-w-xs">
              AI-powered career guidance with personalized learning paths and intelligent job matching.
            </p>
            <div className="flex gap-3 mt-4">
              {[Code2, Share2, Link2].map((Icon, i) => (
                <a key={i} href="#" className="flex h-8 w-8 items-center justify-center rounded-lg bg-white/10 hover:bg-white/20 transition-colors">
                  <Icon className="h-4 w-4" />
                </a>
              ))}
            </div>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-[#64748b] mb-3">Product</p>
            {["Features", "How it Works", "Pricing", "Changelog"].map((item) => (
              <a key={item} href="#" className="block text-sm text-[#94a3b8] hover:text-white transition-colors mb-2">{item}</a>
            ))}
          </div>

          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-[#64748b] mb-3">Company</p>
            {["About", "Blog", "Privacy", "Terms"].map((item) => (
              <a key={item} href="#" className="block text-sm text-[#94a3b8] hover:text-white transition-colors mb-2">{item}</a>
            ))}
          </div>
        </div>

        <div className="border-t border-white/10 pt-6 flex flex-col sm:flex-row items-center justify-between gap-3">
          <p className="text-xs text-[#64748b]">© 2025 CareerVerse. All rights reserved.</p>
          <Link to="/register" className="text-xs text-[#a78bfa] hover:text-[#c4b5fd] transition-colors font-medium">
            Start your career journey →
          </Link>
        </div>
      </div>
    </footer>
  );
}
