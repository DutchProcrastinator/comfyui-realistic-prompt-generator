import { app } from "../../scripts/app.js";

const MASTER_IMAGE_OUTPUTS = [
    "image_1 (flux only)",
    "image_2 (flux only)",
    "image_3 (flux only)",
    "image_4 (flux only)",
    "image_5 (flux only)",
];
const MASTER_NEG_OUTPUT = "negative_prompt (pony only)";
const ENCODER_IMAGE_INPUTS = ["image_1", "image_2", "image_3", "image_4", "image_5"];

function drawStatusOrb(ctx, x, y, state) {
    ctx.save();
    let fill = "#64748b";
    let stroke = "#94a3b8";
    let glow = null;

    if (state === true) {
        fill = "#22c55e";
        stroke = "#bbf7d0";
        glow = "rgba(34, 197, 94, 0.55)";
    } else if (state === false) {
        fill = "#ef4444";
        stroke = "#fecaca";
        glow = "rgba(239, 68, 68, 0.40)";
    }

    if (glow) {
        ctx.shadowColor = glow;
        ctx.shadowBlur = 6;
    }
    ctx.beginPath();
    ctx.arc(x, y, 4.5, 0, Math.PI * 2);
    ctx.fillStyle = fill;
    ctx.fill();

    ctx.shadowBlur = 0;
    ctx.lineWidth = 1.2;
    ctx.strokeStyle = stroke;
    ctx.stroke();
    ctx.restore();
}

app.registerExtension({
    name: "RealisticPromptGenerator.StatusOrbs",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (
            nodeData.name !== "RealisticPromptMaster" &&
            nodeData.name !== "RealisticPromptReferenceEncode"
        ) {
            return;
        }

        const isMaster = nodeData.name === "RealisticPromptMaster";

        const origOnExecuted = nodeType.prototype.onExecuted;
        nodeType.prototype.onExecuted = function (message) {
            if (origOnExecuted) {
                origOnExecuted.apply(this, arguments);
            }
            if (!message) {
                return;
            }
            const activeImages = Array.isArray(message.active_images)
                ? message.active_images
                : [];
            const negativeActive =
                Array.isArray(message.negative_active) && message.negative_active.length > 0
                    ? Boolean(message.negative_active[0])
                    : null;

            this._rpgStatus = {
                activeImages,
                negativeActive,
            };
            this.setDirtyCanvas(true, true);
        };

        const origOnDrawForeground = nodeType.prototype.onDrawForeground;
        nodeType.prototype.onDrawForeground = function (ctx) {
            if (origOnDrawForeground) {
                origOnDrawForeground.apply(this, arguments);
            }
            if (this.flags?.collapsed) {
                return;
            }

            const status = this._rpgStatus || null;
            ctx.save();
            ctx.font = "12px Arial";

            if (isMaster && Array.isArray(this.outputs)) {
                for (let idx = 0; idx < this.outputs.length; idx++) {
                    const out = this.outputs[idx];
                    if (!out) continue;

                    let state = undefined;
                    if (out.name === MASTER_NEG_OUTPUT) {
                        state = status ? status.negativeActive : null;
                    } else {
                        const imgIdx = MASTER_IMAGE_OUTPUTS.indexOf(out.name);
                        if (imgIdx !== -1) {
                            state = status ? Boolean(status.activeImages[imgIdx]) : null;
                        }
                    }

                    if (state === undefined) continue;

                    const pos = this.getConnectionPos(false, idx);
                    const localY = pos[1] - this.pos[1];
                    const label = out.label || out.name;
                    const textW = ctx.measureText(label).width;
                    const orbX = Math.max(12, this.size[0] - 20 - textW - 10);
                    drawStatusOrb(ctx, orbX, localY, state);
                }
            } else if (!isMaster && Array.isArray(this.inputs)) {
                for (let idx = 0; idx < this.inputs.length; idx++) {
                    const inp = this.inputs[idx];
                    if (!inp) continue;

                    const imgIdx = ENCODER_IMAGE_INPUTS.indexOf(inp.name);
                    if (imgIdx === -1) continue;

                    const state = status ? Boolean(status.activeImages[imgIdx]) : null;
                    const pos = this.getConnectionPos(true, idx);
                    const localY = pos[1] - this.pos[1];
                    const label = inp.label || inp.name;
                    const textW = ctx.measureText(label).width;
                    const orbX = Math.min(this.size[0] - 12, 20 + textW + 10);
                    drawStatusOrb(ctx, orbX, localY, state);
                }
            }

            ctx.restore();
        };
    },
});
