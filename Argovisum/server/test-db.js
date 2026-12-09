require('dotenv').config({ path: './Android' });
const mongoose = require('mongoose');

const uri = process.env.MONGODB_URI;

if (!uri) {
  console.error('❌ Error: MONGODB_URI is not defined in your server/.env file!');
  process.exit(1);
}

console.log('🔌 Attempting connection to MongoDB Cloud Atlas...');
// Obfuscating credentials before printing
const obfuscatedUri = uri.replace(/:([^:@]+)@/, ':******@');
console.log(`Target connection URI: ${obfuscatedUri}\n`);

mongoose.connect(uri, { dbName: process.env.MONGODB_NAME })
  .then(() => {
    console.log('✅ Connection Successful!');
    console.log('Your database is online, and credentials are correct.');
    process.exit(0);
  })
  .catch((err) => {
    console.error('❌ Connection Failed!');
    console.error('--------------------------------------------------');
    console.error('Error details:', err.message);
    console.error('--------------------------------------------------');

    if (err.message.includes('auth') || err.message.includes('authentication')) {
      console.log('\n💡 Tip: This is an Authentication Error.');
      console.log('   Please check that your MongoDB Atlas username and password');
      console.log('   in server/.env are correct and contain no special characters');
      console.log('   that require URL encoding (like @, /, :, or +).');
    } else if (err.message.includes('timeout') || err.message.includes('ETIMEDOUT') || err.message.includes('queryTxt ETIMEOUT')) {
      console.log('\n💡 Tip: This is a Network Timeout.');
      console.log('   1. Ensure your IP address is whitelisted under Network Access in MongoDB Atlas.');
      console.log('   2. Confirm that you can reach the cluster over port 27017.');
    } else {
      console.log('\n💡 Tip: Check your network settings and confirm the cluster state in MongoDB Atlas.');
    }
    process.exit(1);
  });
