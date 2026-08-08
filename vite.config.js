import ejs from "ejs";
import fs from "fs";
import path from "path";
import {defineConfig, loadEnv} from "vite";
import vue from "@vitejs/plugin-vue";
import viteCompression from "vite-plugin-compression";

const ejsTransformer = () => {
    // embedded javascript transformer is lodashes mini-language we use in index
    function inlineFile(path) {
        // for embedding svgs
        if (!fs.existsSync(path)) {
            return "";
        }

        return fs.readFileSync(path).toString().replace(/\s+/g, " ");
    }

    return {
        name: "html-ejs",
        transformIndexHtml: {
            order: "pre",
            handler(html, ctx) {
                let env;
                if (ctx.server) {
                    env = ctx.server.config.env;
                } else {
                    let mode = "prod";
                    if (process.argv.includes("--mode")) {
                        mode = process.argv[process.argv.indexOf("--mode") + 1];
                    }
                    env = loadEnv(mode, process.cwd());
                }

                // Vite right now doesn't cooperate with `<%`, so use square brackets
                let transformed = ejs.render(html, {inlineFile, env});
                return transformed;
            },
        },
    };
};

const lucideIcons = () => {
    // serves the lucide checkout at /lucide-icons/ so that dev can pick up icons on the fly.
    // deliberately dev-only: prod inlines the icons we use into src/scripts/icons.js (npm run icons)
    // so they work offline, and we don't want the full ~1600 icon repo copied into dist.
    const iconsPath = process.env.LUCIDE_PATH || "../../lucide/icons";

    return {
        name: "lucide-icons",
        apply: "serve",
        configureServer(server) {
            server.middlewares.use("/lucide-icons", (req, res, next) => {
                let name = decodeURIComponent(req.url.split("?")[0].replace(/^\//, ""));
                if (!/^[a-z0-9-]+\.svg$/.test(name)) {
                    return next();
                }

                let file = path.join(iconsPath, name);
                if (!fs.existsSync(file)) {
                    res.statusCode = 404;
                    return res.end();
                }

                res.setHeader("Content-Type", "image/svg+xml");
                res.end(fs.readFileSync(file));
            });
        },
    };
};

// https://vitejs.dev/config/
export default defineConfig({
    plugins: [
        ejsTransformer(),
        lucideIcons(),
        vue(),
        viteCompression({algorithm: "brotliCompress", verbose: false}),
    ],
    resolve: {
        alias: [{find: "@", replacement: "/src"}],
    },
    css: {
        preprocessorOptions: {
            scss: {
                additionalData: `@use "@/styles/mixins.scss" as mixins;`,
                api: "modern-compiler", // or "modern"
            },
        },
    },
    server: {
        port: 8085,
    },
});
