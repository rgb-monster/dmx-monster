<script>
    import {h, reactive} from "vue";
    import icons from "@/scripts/icons.js";

    let devIcons = reactive({});

    export default {
        name: "Icon",
        props: {
            name: String,
            filled: [Boolean, String],
        },
        computed: {
            filledBool: state => state.filled == true || state.filled == "true",
        },
        watch: {
            name: {
                immediate: true,
                handler() {
                    this.fetchDevIcon();
                },
            },
        },
        methods: {
            async fetchDevIcon() {
                // in prod every icon we use is inlined in icons.js; in dev we grab whatever the
                // template asks for straight off the lucide checkout, so adding one doesn't
                // require a recompile
                if (import.meta.env.MODE != "development" || !this.name) {
                    return;
                }

                if (this.name in devIcons) {
                    return;
                }
                devIcons[this.name] = null;

                try {
                    let res = await fetch(`/lucide-icons/${this.name}.svg`);
                    if (res.ok) {
                        let svg = await res.text();
                        let contentsRe = /<svg[^>]*>(?<contents>(.|\n)*)<\/svg>/m;
                        let contents = contentsRe.exec(svg)?.groups.contents;
                        if (contents) {
                            devIcons[this.name] = contents.trim();
                        }
                    }
                } catch (e) {
                    console.error(`Failed to fetch icon: ${this.name}`, e);
                }
            },
        },

        render() {
            if (!this.name) {
                return;
            }

            let svgContent = icons[this.name]?.svg;
            if (!svgContent && import.meta.env.MODE == "development") {
                svgContent = devIcons[this.name];
            }

            return h("svg", {
                class: ["icon", this.filledBool ? "filled" : null],
                "data-name": this.name,
                viewBox: "0 0 24 24",
                innerHTML: svgContent || "",
            });
        },
    };
</script>

<style lang="scss">
    .icon {
        box-sizing: content-box;
        font-size: 24px;
        height: 1em;
        width: 1em;
        stroke: currentColor;
        fill: none;
        stroke-width: 1.5;
        stroke-linecap: round;
        stroke-linejoin: round;

        &.filled {
            fill: currentColor;
        }
    }
</style>
