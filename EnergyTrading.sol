// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract EnergyTrading {

    /* ========================= STATE ========================= */

    uint public energyCounter = 0;
    uint public tradeCounter = 0;

    uint public totalSupply = 0;
    uint public totalDemand = 0;

    uint public basePrice = 5; // base reference price in wei
    uint public currentMarketPrice = 5;

    uint public priceHistoryCounter = 0;

    bool private locked;

    /* ========================= EVENTS ========================= */

    event UserRegistered(address indexed user, bool isProducer);
    event EnergyListed(uint indexed energyId, address indexed producer, uint energyAmount);
    event EnergyPurchased(
        uint indexed tradeId,
        uint indexed energyId,
        address indexed buyer,
        uint unitsBought,
        uint priceUsed
    );
    event PriceUpdated(uint newPrice);

    /* ========================= STRUCTS ========================= */

    struct User {
        bool isProducer;
        bool isRegistered;
    }

    struct EnergyListing {
        uint energyId;
        address payable producer;
        uint energyAmount;
        bool isAvailable;
    }

    struct Trade {
        uint tradeId;
        uint energyId;
        address buyer;
        uint unitsBought;
        uint totalCost;
        uint timestamp;
        uint priceAtPurchase;
    }

    struct PriceRecord {
        uint timestamp;
        uint price;
    }

    /* ========================= STORAGE ========================= */

    mapping(address => User) public users;
    mapping(uint => EnergyListing) public energyListings;
    mapping(uint => Trade) public trades;
    mapping(uint => PriceRecord) public priceHistory;

    /* ========================= MODIFIERS ========================= */

    modifier onlyRegistered() {
        require(users[msg.sender].isRegistered, "Not registered");
        _;
    }

    modifier nonReentrant() {
        require(!locked, "Reentrancy detected");
        locked = true;
        _;
        locked = false;
    }

    /* ========================= USER ========================= */

    function registerUser(bool _isProducer) public {
        require(!users[msg.sender].isRegistered, "Already registered");

        users[msg.sender] = User(_isProducer, true);

        emit UserRegistered(msg.sender, _isProducer);
    }

    /* ========================= LIST ENERGY ========================= */

    function listEnergy(uint _energyAmount)
        public
        onlyRegistered
    {
        require(users[msg.sender].isProducer, "Only producers allowed");
        require(_energyAmount > 0, "Invalid amount");

        energyCounter++;

        energyListings[energyCounter] = EnergyListing(
            energyCounter,
            payable(msg.sender),
            _energyAmount,
            true
        );

        totalSupply += _energyAmount;

        emit EnergyListed(energyCounter, msg.sender, _energyAmount);

        _updatePrice();
    }

    /* ========================= BUY ENERGY ========================= */

    function buyEnergy(uint _energyId, uint _unitsToBuy)
        public
        payable
        onlyRegistered
        nonReentrant
    {
        require(!users[msg.sender].isProducer, "Producers cannot buy");
        require(_energyId > 0 && _energyId <= energyCounter, "Invalid ID");

        EnergyListing storage listing = energyListings[_energyId];

        require(listing.isAvailable, "Energy not available");
        require(_unitsToBuy > 0, "Invalid units");
        require(_unitsToBuy <= listing.energyAmount, "Not enough energy");

        uint executionPrice = currentMarketPrice;
        uint totalCost = _unitsToBuy * executionPrice;

        require(msg.value == totalCost, "Incorrect payment");

        /* -------- STATE UPDATE FIRST (SECURITY BEST PRACTICE) -------- */

        listing.energyAmount -= _unitsToBuy;
        totalSupply -= _unitsToBuy;
        totalDemand += _unitsToBuy;

        if (listing.energyAmount == 0) {
            listing.isAvailable = false;
        }

        /* -------- PAYMENT -------- */

        listing.producer.transfer(totalCost);

        /* -------- RECORD TRADE -------- */

        tradeCounter++;

        trades[tradeCounter] = Trade(
            tradeCounter,
            _energyId,
            msg.sender,
            _unitsToBuy,
            totalCost,
            block.timestamp,
            executionPrice
        );

        emit EnergyPurchased(
            tradeCounter,
            _energyId,
            msg.sender,
            _unitsToBuy,
            executionPrice
        );

        /* -------- UPDATE MARKET PRICE -------- */

        _updatePrice();
    }

    /* ========================= DYNAMIC PRICING ========================= */

    function _updatePrice() internal {

        if (totalSupply == 0) {
            currentMarketPrice = basePrice * 2;
        } else {
            // Scale before division to avoid integer precision loss
            uint scaledPrice = (basePrice * (totalDemand + 1) * 1e18) / totalSupply;

            currentMarketPrice = scaledPrice / 1e18;

            // Prevent zero pricing
            if (currentMarketPrice == 0) {
                currentMarketPrice = 1;
            }
        }

        priceHistoryCounter++;

        priceHistory[priceHistoryCounter] = PriceRecord(
            block.timestamp,
            currentMarketPrice
        );

        emit PriceUpdated(currentMarketPrice);
    }

    /* ========================= VIEW FUNCTIONS ========================= */

    function getPriceHistory(uint _id)
        public
        view
        returns (uint timestamp, uint price)
    {
        PriceRecord memory p = priceHistory[_id];
        return (p.timestamp, p.price);
    }
}