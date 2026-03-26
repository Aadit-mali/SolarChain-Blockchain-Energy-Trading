let provider
let signer
let contract
let currentAccount

/* CONTRACT SETTINGS */

const contractAddress = "0x2BBFDB62B9211Fd019AcBf4b900899377ae76195"

const abi = [

"function registerUser(bool _isProducer)",
"function listEnergy(uint _energyAmount)",
"function buyEnergy(uint _energyId,uint _unitsToBuy) payable",

"function energyCounter() view returns(uint)",
"function tradeCounter() view returns(uint)",
"function totalSupply() view returns(uint)",
"function totalDemand() view returns(uint)",
"function currentMarketPrice() view returns(uint)",

"function energyListings(uint) view returns(uint energyId,address producer,uint energyAmount,bool isAvailable)",

"function trades(uint) view returns(uint tradeId,uint energyId,address buyer,uint unitsBought,uint totalCost,uint timestamp,uint priceAtPurchase)",

"function priceHistoryCounter() view returns(uint)",
"function getPriceHistory(uint) view returns(uint timestamp,uint price)"

]

/* WALLET CONNECT */

async function connectWallet(){

if(!window.ethereum){

alert("Install MetaMask")

return

}

provider = new ethers.providers.Web3Provider(window.ethereum)

await provider.send("eth_requestAccounts",[])

signer = provider.getSigner()

currentAccount = await signer.getAddress()

document.getElementById("walletAddress").innerText =
currentAccount.substring(0,6)+"..."+currentAccount.slice(-4)

contract = new ethers.Contract(contractAddress,abi,signer)

loadDashboard()
loadMarketplace()
loadTrades()
loadChart()

}

/* RESET INPUTS WHEN WALLET CHANGES */

if(window.ethereum){

window.ethereum.on("accountsChanged",()=>{

location.reload()

})

}

/* SIDEBAR NAVIGATION */

function showSection(section){

document.querySelectorAll(".section").forEach(sec=>{

sec.classList.remove("active")

})

document.getElementById(section).classList.add("active")

}

/* REGISTER USER */

async function registerUser(){

try{

let role = document.getElementById("role").value === "true"

let tx = await contract.registerUser(role)

await tx.wait()

alert("User registered")

}catch(error){

console.error(error)
alert("Registration failed")

}

}

/* LIST ENERGY */

async function listEnergy(){

try{

let amount = document.getElementById("energyAmount").value

let tx = await contract.listEnergy(amount)

await tx.wait()

alert("Energy listed")

document.getElementById("energyAmount").value=""

loadDashboard()
loadMarketplace()

}catch(error){

console.error(error)
alert("Listing failed")

}

}

/* BUY ENERGY */

async function buyEnergy(){

try{

let id = document.getElementById("energyId").value
let units = document.getElementById("units").value

let price = await contract.currentMarketPrice()

let totalCost = price * units

let tx = await contract.buyEnergy(id,units,{value:totalCost})

await tx.wait()

alert("Energy purchased")

document.getElementById("energyId").value=""
document.getElementById("units").value=""

loadDashboard()
loadTrades()
loadMarketplace()

}catch(error){

console.error(error)
alert("Purchase failed")

}

}

/* VIEW TRADE */

async function viewTrade(){

try{

let id = document.getElementById("tradeId").value

let trade = await contract.trades(id)

document.getElementById("tradeOutput").innerText =

"Buyer: "+trade.buyer+
" | Units: "+trade.unitsBought+
" | Price: "+trade.priceAtPurchase

}catch(error){

console.error(error)

}

}

/* LOAD DASHBOARD */

async function loadDashboard(){

let listings = await contract.energyCounter()
let trades = await contract.tradeCounter()
let price = await contract.currentMarketPrice()
let supply = await contract.totalSupply()

document.getElementById("totalListings").innerText=listings
document.getElementById("totalTrades").innerText=trades
document.getElementById("marketPrice").innerText=price
document.getElementById("totalSupply").innerText=supply

}

/* MARKETPLACE TABLE */

async function loadMarketplace(){

let table = document.querySelector("#marketTable tbody")

table.innerHTML=""

let count = await contract.energyCounter()

for(let i=1;i<=count;i++){

let item = await contract.energyListings(i)

let row =

`
<tr>

<td>${item.energyId}</td>
<td>${item.producer.substring(0,6)}...</td>
<td>${item.energyAmount}</td>
<td>${item.isAvailable ? "Available":"Sold"}</td>

</tr>
`

table.innerHTML += row

}

}

/* TRADE HISTORY */

async function loadTrades(){

let table = document.querySelector("#tradeTable tbody")

table.innerHTML=""

let count = await contract.tradeCounter()

for(let i=1;i<=count;i++){

let trade = await contract.trades(i)

let row =

`
<tr>

<td>${trade.tradeId}</td>
<td>${trade.energyId}</td>
<td>${trade.buyer.substring(0,6)}...</td>
<td>${trade.unitsBought}</td>
<td>${trade.priceAtPurchase}</td>

</tr>
`

table.innerHTML += row

}

}

/* PRICE CHART */

async function loadChart(){

let count = await contract.priceHistoryCounter()

let prices=[]
let labels=[]

for(let i=1;i<=count;i++){

let record = await contract.getPriceHistory(i)

labels.push(i)
prices.push(record.price)

}

const ctx = document.getElementById("priceChart").getContext("2d")

new Chart(ctx,{
type:"line",
data:{
labels:labels,
datasets:[{
label:"Energy Market Price",
data:prices,
borderColor:"#22c55e",
backgroundColor:"rgba(34,197,94,0.2)",
tension:0.4
}]
},
options:{
responsive:true,
plugins:{
legend:{display:true}
}
}
})

}