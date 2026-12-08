require('dotenv').config();
const mongoose = require('mongoose');
const connectDB = require('../config/db');
const Hub = require('../models/Hub');

const hubsData = [
  {
    name: 'Ahmedabad Central Hub',
    city: 'Ahmedabad',
    pincode: '380001',
    isOperational: true,
  },
  {
    name: 'Surat Ring Road Hub',
    city: 'Surat',
    pincode: '395002',
    isOperational: true,
  },
  {
    name: 'Vadodara Express Hub',
    city: 'Vadodara',
    pincode: '390001',
    isOperational: true,
  },
  {
    name: 'Rajkot Maintenance Hub',
    city: 'Rajkot',
    pincode: '360001',
    isOperational: false,
  },
];

const seedHubs = async () => {
  try {
    await connectDB();

    await Hub.deleteMany({});
    const insertedHubs = await Hub.insertMany(hubsData);

    console.log(`Seeded ${insertedHubs.length} hubs successfully:`);
    insertedHubs.forEach((hub) => {
      console.log(`- ${hub.name} (${hub.city}, ${hub.pincode}) | Operational: ${hub.isOperational} | ID: ${hub._id}`);
    });
  } catch (error) {
    console.error('Error seeding hubs:', error.message);
    process.exitCode = 1;
  } finally {
    await mongoose.connection.close();
  }
};

seedHubs();
