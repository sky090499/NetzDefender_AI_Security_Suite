import React from 'react';
import { motion } from 'framer-motion';

const StatCard = ({ title, value, icon: Icon, color, details }) => {
  return (
    <motion.div 
      className={`bg-gray-800 p-6 rounded-2xl border border-gray-700/50 flex flex-col justify-between`}
      whileHover={{ scale: 1.03, backgroundColor: '#374151' }}
      transition={{ type: 'spring', stiffness: 300 }}
    >
      <div className="flex justify-between items-start">
        <h3 className="text-lg font-medium text-gray-400">{title}</h3>
        <div className={`p-2 rounded-lg bg-${color}-500/10`}>
          <Icon className={`h-6 w-6 text-${color}-400`} />
        </div>
      </div>
      <div>
        <p className="text-4xl font-bold mt-2">{value}</p>
        {details && <p className="text-sm text-gray-500 mt-1">{details}</p>}
      </div>
    </motion.div>
  );
};

export default StatCard;