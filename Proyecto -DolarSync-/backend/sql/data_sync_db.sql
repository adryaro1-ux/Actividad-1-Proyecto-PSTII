-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jan 15, 2026 at 05:52 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `data_sync_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `reports`
--

CREATE TABLE `reports` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `nombre_apellido` varchar(255) NOT NULL,
  `cedula` varchar(50) NOT NULL,
  `contratante` varchar(255) NOT NULL,
  `num_control` varchar(50) NOT NULL,
  `proveedor` varchar(255) NOT NULL,
  `estado` varchar(100) NOT NULL,
  `patologia` varchar(255) NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  `tratamiento` varchar(255) NOT NULL,
  `observaciones` text DEFAULT NULL,
  `fecha_creado` datetime DEFAULT current_timestamp(),
  `fecha_modificado` datetime DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `reports`
--

INSERT INTO `reports` (`id`, `user_id`, `nombre_apellido`, `cedula`, `contratante`, `num_control`, `proveedor`, `estado`, `patologia`, `monto`, `tratamiento`, `observaciones`, `fecha_creado`, `fecha_modificado`) VALUES
(9, 5, 'Vivian Cortez', '12.345.678', 'xxxxxx', 'xxxxxxxx', 'Angelitos S.A', 'Miranda', 'xxxxxxx', 67826.61, '', 'En proceso', '2026-01-15 11:30:28', '2026-01-15 12:24:49'),
(10, 6, 'Juan Mendoza', '20.400.140', 'xxxxxx', 'xxxxxxxx', 'Hermanos Luz S.A', 'Falcon', 'xxxxxxx', 48566.28, '', 'En proceso', '2026-01-15 11:34:30', '2026-01-15 12:25:00'),
(11, 6, 'Carlos Rojas', '22.312.222', 'xxxxxx', 'xxxxxxxx', 'Alta Villa', 'Distrito Capital', 'xxxxxxx', 33440.19, '', 'Ninguna', '2026-01-15 11:53:14', '2026-01-15 11:53:14'),
(12, 5, 'Sabrina Burgos', '26.788.000', 'xxxxxx', 'xxxxxxxx', 'Gran Carlotta', 'Guarico', 'xxxxxxx', 22044.75, '', 'En proceso', '2026-01-15 11:54:28', '2026-01-15 12:26:01'),
(13, 5, 'Daniel Serrada', '10.100.010', 'xxxxxx', 'xxxxxxxx', 'Alta Villa', 'Distrito Capital', 'xxxxxxx', 67151.70, '', 'En proceso', '2026-01-15 12:27:34', '2026-01-15 12:27:34'),
(14, 6, 'Elian Perez', '22.742.198', 'xxxxxx', 'xxxxxxxx', 'Intercorp S.A', 'Miranda', 'xxxxxxx', 79137.26, '', 'No han entregado las examenes principales', '2026-01-15 12:30:53', '2026-01-15 12:30:53');

-- --------------------------------------------------------

--
-- Table structure for table `tipo_cambio`
--

CREATE TABLE `tipo_cambio` (
  `id` int(11) NOT NULL,
  `valor` decimal(10,4) NOT NULL,
  `fecha_hora` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tipo_cambio`
--

INSERT INTO `tipo_cambio` (`id`, `valor`, `fecha_hora`) VALUES
(74, 223.6500, '2025-10-30 17:46:20'),
(75, 221.7400, '2025-10-29 17:50:20'),
(76, 223.9600, '2025-10-31 21:25:41'),
(77, 226.1300, '2025-11-04 19:27:33'),
(78, 231.0900, '2025-11-11 09:22:36'),
(79, 233.5600, '2025-11-13 09:26:55'),
(80, 234.8700, '2025-11-14 09:46:32'),
(81, 236.8400, '2025-11-18 09:39:34'),
(82, 237.7500, '2025-11-19 09:54:19'),
(83, 243.1100, '2025-11-25 09:49:14'),
(84, 249.2000, '2025-12-03 09:35:29'),
(85, 262.1000, '2025-12-10 08:23:02'),
(86, 330.3800, '2026-01-13 10:11:37'),
(87, 336.4600, '2026-01-14 10:47:56');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(80) NOT NULL,
  `ultimo_login` datetime DEFAULT NULL,
  `rol` varchar(50) NOT NULL DEFAULT 'Operador',
  `activo` tinyint(1) NOT NULL DEFAULT 1,
  `fecha_registro` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `ultimo_login`, `rol`, `activo`, `fecha_registro`) VALUES
(1, 'Soport_LogicoSH', 'adminSH', NULL, 'Administrador', 1, '2025-12-10 09:55:34'),
(3, 'Arelis Camacaro', 'Relisca001', NULL, 'Gerente', 1, '2025-12-10 09:55:34'),
(4, 'Luis Garrido', 'LuisSH002', NULL, 'Coordinador', 1, '2026-01-14 11:15:52'),
(5, 'Gabriel Alfonso', 'Gbriel003', NULL, 'Operador', 1, '2026-01-14 12:34:26'),
(6, 'Ramona Carrillo', 'Ramcar004', NULL, 'Operador', 1, '2026-01-14 12:35:01');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `reports`
--
ALTER TABLE `reports`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `tipo_cambio`
--
ALTER TABLE `tipo_cambio`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `reports`
--
ALTER TABLE `reports`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT for table `tipo_cambio`
--
ALTER TABLE `tipo_cambio`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=88;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `reports`
--
ALTER TABLE `reports`
  ADD CONSTRAINT `reports_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
