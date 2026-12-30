/** @type {import('next').NextConfig} */
const nextConfig = {
  // The radio is free now; old links to the subscribe page go home.
  async redirects() {
    return [{ source: "/subscribe", destination: "/", permanent: false }];
  },
};
export default nextConfig;
