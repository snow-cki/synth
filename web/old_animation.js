import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const {score, bpm} = await d3.json("./score.json")

// midi has a range of 0 - 127, but whole range is rarely used. AI suggests comfortable ranges:
// 21-108 -> full piano range
// 36-84 -> most of the melodies will fit inside
// 48-72 -> narrow, but should be enough for first pass

// 84 - 36 gives 48 possible notes
const boxWidth = 1200
const boxHeight = 400
const beatWidth = 20
const bitHeight = 4
const midiRange = [36,84]
const beatsCap = 50 // how many beats we want to show at a time
console.log(score)
//initial render

const scaleTime = d3.scaleLinear()
.domain([0, beatsCap])
.range([0, boxWidth]);

// podaje midi, dostaje Y
// domain - to co podaje
// range 0 to co dostaje
const scaleMidi = d3.scaleLinear()
.domain(midiRange)
.range([0, boxHeight]);

d3.select("#timeline")
    .style("border", "1px solid red");

const timelinePoints = score.map(({start, midi}) => [start, midi])
const myLine = d3.line()
  .x(d => scaleTime(d[0]))
  .y(d => scaleMidi(d[1]))
  .curve(d3.curveCatmullRom.alpha(0.5))

const path = d3.select("#timeline")
  .append("path")
  .attr("fill", "none")
  .attr("stroke", "steelblue")
  .attr("stroke-width", 2)

function updateTrail(currentBeat){
    const visible = timelinePoints.filter(([x, y]) => x <= currentBeat)
    if (visible.length > 1){
        path.attr('d', myLine(visible))
    } else {
        path.attr('d', null)
    }
}

function renderBeats(score, visible=true){
    for (const {start, midi, duration} of score){
        d3.select("#timeline")
        .append("circle")

        .attr("cx", scaleTime(start))
        .attr("cy", scaleMidi(midi))
        .attr("r", 4)
        .attr("fill", "steelblue")
        .attr('opacity', visible ? 1 : 0)
        .attr("data-beat", start)
        .attr("data-midi", midi)
        .attr("data-duration", duration)
    }
}
function clearTimeline(){
    d3.selectAll("#timeline circle").remove()
}
function updateBeatOpacity(currentBeat){
    d3.selectAll("#timeline circle")
    .attr("opacity", function () {
        return +this.getAttribute("data-beat") <= currentBeat ? 1 : 0
    })
    .each(function () {
        if(+this.getAttribute("data-beat") <= currentBeat && +this.getAttribute('width') === 0){
            d3.select(this)
                .transition()
                .duration(60 / bpm * 1000 * this.getAttribute('data-duration'))
                .attr("width", +beatWidth * this.getAttribute('data-duration'))
        }
    })
}

function calcPositionBetweenBeats(currentBeat, prevBeat, nextBeat){
    const t = (currentBeat - prevBeat[0]) / (nextBeat[0] - prevBeat[0])
    const nowMidi = prevBeat.midi
}
renderBeats(score, false)
const audio = document.querySelector("audio")

audio.addEventListener("timeupdate", () => {
    const currentBeat = audio.currentTime * bpm / 60
    updateTrail(currentBeat)
    updateBeatOpacity(currentBeat)
})

audio.addEventListener('ended', () => {
    clearTimeline();
    renderBeats(score, false);
    path.attr("d", null)
});

// console.log(score)
// d3.select("#timeline")
//     .append("rect")
//     .attr("x", 20)
//     .attr("y", 20)
//     .attr("width", 60)
//     .attr("height", 60)
//     .attr("fill", "steelblue")

// function animate(){
//     d3.select('#timeline circle')
//         .transition().duration(1000).attr('x', 120)
//         .transition().duration(1000).attr('x', 0)
//         .on("end", animate)
// }

// animate()

// const makeLine = d3.line();

// const points = [
//     [20, 20],
//     [40, 500],
//     [60, 0]
// ];

// const pathData = makeLine(points);

// d3.select("#timeline")
// .append("path")
// .attr('d', pathData)
// .attr("stroke", "steelblue")
