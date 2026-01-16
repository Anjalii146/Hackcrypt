/** @type {import('next').NextConfig} */
const nextConfig = {
    // Disable Turbopack to use stable webpack compiler
    experimental: {
        turbo: undefined,
    },
};

export default nextConfig;
