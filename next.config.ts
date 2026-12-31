import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  reactStrictMode: true,
  outputFileTracingRoot: __dirname,
  // If using Turbopack, you can also specify its root explicitly:
  // turbopack: { root: __dirname },
  // The homepage is the 3D page in public/home, Loomwright is a plain page in public/projects. The other project pages are normal Next.js pages.
  async rewrites() {
    return { beforeFiles: [{ source: '/', destination: '/home/index.html' }, { source: '/projects/loomwright', destination: '/projects/loomwright/index.html' }], afterFiles: [], fallback: [] };
  },
  images: {
    unoptimized: true,
    dangerouslyAllowSVG: true,
    contentDispositionType: 'attachment',
    contentSecurityPolicy: "default-src 'self'; script-src 'none'; sandbox;",
  },
};

export default nextConfig;
