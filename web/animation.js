import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

// midi has a range of 0 - 127, but whole range is rarely used. AI suggests comfortable ranges:
// 21-108 -> full piano range
// 36-84 -> most of the melodies will fit inside
// 48-72 -> narrow, but should be enough for first pass

// 84 - 36 gives 48 possible notes
const boxWidth = 1280
const boxHeight = 720
const midiRange = [36,84]
const tipX = boxWidth * 0.72;
const windowSeconds = 5;
const paddingY = 200;
const score = await d3.json('score.json');
let frameId = null

const formatMinutes = d3.format("02d")
const formatSeconds = d3.format("02d")

const scaleTime = d3.scaleLinear()
.domain([0- windowSeconds, 0])
.range([0, tipX]);

// podaje midi, dostaje Y
// domain - to co podaje
// range 0 to co dostaje
const scaleMidi = d3.scaleLinear()
.domain(midiRange)
.range([paddingY, boxHeight]);

d3.select("#timeline")
    .style("border", "1px solid red");

const timerLabel = d3.select("#timeline").append("text").attr('x', 20).attr('y', 20)
            .attr("text-anchor", "start")
            .attr("dominant-baseline", "middle")
            .attr("font-size", 11)
            .attr("font-family", 'Jost')

function midi_to_hz(midi_value){
    return 440 * Math.pow(2, (midi_value - 69) / 12)
}

function dedupVoiceLabels(voices){
    const voicesSrtd = [...voices].sort((a, b) => a.getLabelY() - b.getLabelY())
    const minDistance = 10;
    let lastLabelY = -Infinity;
    for (const voice of voicesSrtd){
        if((voice.getLabelY() - lastLabelY < minDistance)){
            voice.textLabel.text("")
        } else {
            lastLabelY = voice.getLabelY();
        }
    }
}

class Voice{
    constructor(id){
        this.id = id;
        this.line = d3.line()
            .x(d => scaleTime(d['t']))
            .y(d => scaleMidi(d['midi']))
            .curve(d3.curveMonotoneX)
        this.path = d3.select("#timeline")
            .append("path")
            .attr("fill", "none")
            .attr("stroke", "black")
            .attr("stroke-width", 2)
            .attr("data-voice", id)
        this.tip =  d3.select("#timeline")
            .append("circle")
            .attr("r", 4)
            .attr("cx", tipX)
            .attr("fill", "black")
            .attr("data-voice", id)
        this.textLabel = d3.select("#timeline")
            .append("text")
            .attr("x", tipX + 10)
            .attr("text-anchor", "start")
            .attr("dominant-baseline", "middle")
            .attr("font-size", 11)
            .attr("font-family", 'Jost')
            .attr("data-voice", id)
        this.samples = []
    }

    trimSamples(now){
        this.samples = this.samples.filter(sample => sample.t >= now - windowSeconds)
    }

    addSample(sample){
        this.samples.push(sample)
    }

    refreshPath(){
        this.path.attr("d", this.samples.length >= 2 ? this.line(this.samples) : null)
    }
    moveTip(sample){
        this.tip.attr('cy', scaleMidi(sample.midi))
        this.textLabel.attr("y", scaleMidi(sample.midi))
        this.textLabel.text( `${d3.format(".1f")(midi_to_hz(sample.midi))} Hz` )
    }

    tick(newSample){
        this.addSample(newSample)
        this.trimSamples(newSample.t)
        this.refreshPath()
        this.moveTip(newSample)
    }

    clear(){
        this.samples = []
        this.path.attr("d", null)
    }

    getLabelY(){
        return parseFloat(this.textLabel.attr("y"))
    }
}

// arr has to be sorted
function find_last_match(arr, callback){
    let last_match = arr[0]
    for(const el of arr){
        if(callback(el)){
            last_match = el
        } else break
    }
    return last_match
}

function clamp01(t) {
    return Math.max(0, Math.min(1, t))
  }
  function smoothstep(t) {
    t = clamp01(t)
    return t * t * (3 - 2 * t)
  }
  /** MIDI for one voice at time `now` (seconds), from piece.events */
function midiAt(events, voiceIndex, now) {
    const curr = find_last_match(events, (e) => e.t <= now)
    const currIndex = events.indexOf(curr)
    const prev = currIndex > 0 ? events[currIndex - 1] : curr
    const from = prev.targets[voiceIndex]
    const to = curr.targets[voiceIndex]
    if (curr.glide === 0) return to
    const u = smoothstep((now - curr.t) / curr.glide)
    return from + (to - from) * u
  }

const voices = d3.range(score.voiceCount).map((id) => (new Voice(id)));

function tick() {
    const now = audio.currentTime
    const currentEvent = find_last_match(score.events, (event) => event.t <= now );

    scaleTime.domain([now - windowSeconds, now])
    voices.forEach((voice, i) => {
        const newSample = { t: now, midi: midiAt(score.events, i, now) }
        voice.tick(newSample)
    })
    dedupVoiceLabels(voices)
    const minutes = Math.floor(now / 60)
    const seconds = Math.floor(now % 60)
    timerLabel.text(`${formatMinutes(minutes)}:${formatSeconds(seconds)}`)
    requestAnimationFrame(tick)
}


const audio = document.querySelector("audio")

audio.addEventListener("playing", () => {
    if(!frameId){
        frameId = requestAnimationFrame(tick) 
    }
})

audio.addEventListener("pause", () => {
    cancelAnimationFrame(frameId)
    frameId = null
})

audio.addEventListener('ended', () => {
    voices.forEach(voice => voice.clear());
    cancelAnimationFrame(frameId)
    frameId = null
});
