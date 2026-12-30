<script>
    import {DMX} from "dmx-web-api";
    import {useConfig} from "@/stores/config.js";
    import {useDMX} from "@/stores/dmx.js";

    export default {
        name: "LightsConnectorToggle",
        data() {
            return {
                config: useConfig(),
                dmx: useDMX(),
                backends: DMX.backends,
            };
        },
        computed: {
            accessible: state => state.dmx.accessible,
        },

        methods: {
            onToggleClick(event) {
                // while disconnected a plain click connects, and ctrl+click opens the connection type menu
                if (!this.accessible && !event.ctrlKey) {
                    event.preventDefault();
                    event.stopPropagation();
                    this.dmx.connect(true);
                }
            },

            changeBackend(backend) {
                this.config.setBackend(backend.label);
                this.dmx.accessible = false;
                this.dmx.connect(true);
            },
        },
    };
</script>

<template>
    <div class="lights-connector-toggle">
        <Dropdown class="plain">
            <template #toggle>
                <button class="lights-button" :class="{'not-connected': !accessible}" @click="onToggleClick">
                    <Icon :name="accessible ? 'toggle-right' : 'toggle-left'" />
                    <div>{{ accessible ? "DMX connected!" : "Not connected to DMX" }}</div>
                </button>
            </template>
            <template #menu>
                <button
                    v-for="(backend, idx) in backends"
                    :key="idx"
                    class="menu-item"
                    @click="changeBackend(backend)"
                >
                    {{ backend.label }}
                </button>
            </template>
        </Dropdown>
    </div>
</template>

<style lang="scss">
    .lights-connector-toggle {
        display: contents;
        font-weight: 600;

        .lights-button {
            display: flex;
            align-items: center;
            gap: 5px;
            border: 1px solid var(--border-2);
            padding: 5px 10px;
            border-radius: 10px;

            --color: var(--constructive);

            background: var(--color);
            color: var(--dark);
            border: none;

            .icon {
                margin-right: 0;
            }

            &.not-connected {
                --color: var(--destructive);
            }
        }
    }
</style>
