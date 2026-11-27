import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

// midi has a range of 0 - 127, but whole range is rarely used. AI suggests comfortable ranges:
// 21-108 -> full piano range
// 36-84 -> most of the melodies will fit inside
// 48-72 -> narrow, but should be enough for first pass

// 84 - 36 gives 48 possible notes
const boxWidth = 1200
const boxHeight = 400
const midiRange = [36,84]
const tipX = boxWidth * 0.72;
const midi = 80;
const windowSeconds = 5;
let samples = []
const start = performance.now()

const scaleTime = d3.scaleLinear()
.domain([start - windowSeconds, start])
.range([0, tipX]);

// podaje midi, dostaje Y
// domain - to co podaje
// range 0 to co dostaje
const scaleMidi = d3.scaleLinear()
.domain(midiRange)
.range([0, boxHeight]);

d3.select("#timeline")
    .style("border", "1px solid red");

const line = d3.line()
  .x(d => scaleTime(d['t']))
  .y(d => scaleMidi(d['midi']))
  .curve(d3.curveCatmullRom.alpha(0.5))

const circle = d3.select('#timeline') 
.append("circle")
.attr("r", 4)
.attr('cx', tipX)
.attr("fill", "black")

const path = d3.select("#timeline")
  .append("path")
  .attr("fill", "none")
  .attr("stroke", "black")
  .attr("stroke-width", 2)



function tick() {
    const now = (performance.now() - start) / 1000
    const newPoint ={t: now, midi}
    samples.push(newPoint)
    samples = samples.filter(sample => sample.t >= now - windowSeconds)
    circle.attr('cy', scaleMidi(newPoint.midi))
    path.attr("d", samples.length >= 2 ? line(samples) : null)
    scaleTime.domain([now - windowSeconds, now])
    requestAnimationFrame(tick)  // schedule the next frame
}


const audio = document.querySelector("audio")

audio.addEventListener("play", () => {
    requestAnimationFrame(tick) 
})

audio.addEventListener('ended', () => {
    samples = []
});

 // start the loop
