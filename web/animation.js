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

// console.log(score)
//initial render

function renderBeats(score, visible=true){
    for (const [startBeat, midiNote, durationBeats] of score){
        d3.select("#timeline")
        .append("rect")
        .attr("x", startBeat * beatWidth)
        .attr("y", boxHeight - (midiNote * bitHeight)) //needs inversing, as y gets higher when position gets lower
        .attr('width', 0) // 40px = 1 beat
        .attr('height', bitHeight)
        .attr("fill", "steelblue")
        .attr('opacity', visible ? 1 : 0)
        .attr("data-beat", startBeat)
        .attr("data-midi", midiNote)
        .attr("data-duration", durationBeats)
    }
}
function updateBeatOpacity(currentBeat){
    d3.selectAll("#timeline rect")
    .attr("opacity", function () {
        return +this.getAttribute("data-beat") <= currentBeat ? 1 : 0
    })
    .each(function () {
        if(+this.getAttribute("data-beat") <= currentBeat && +this.getAttribute('width') === 0){
            d3.select(this)
                .transition()
                .duration(60 / bpm * 1000 * this.getAttribute('data-duration'))
                .attr("width", +beatWidth)
        }
    })
}
renderBeats(score, false)
const audio = document.querySelector("audio")

audio.addEventListener("timeupdate", () => {
    const currentBeat = audio.currentTime * bpm / 60
    updateBeatOpacity(currentBeat)
})

// console.log(score)
// d3.select("#timeline")
//     .append("rect")
//     .attr("x", 20)
//     .attr("y", 20)
//     .attr("width", 60)
//     .attr("height", 60)
//     .attr("fill", "steelblue")

// function animate(){
//     d3.select('#timeline rect')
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
