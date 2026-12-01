-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: enviomx
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `usuarios`
--

DROP TABLE IF EXISTS `usuarios`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuarios` (
  `id_usuario` int NOT NULL AUTO_INCREMENT,
  `id_rol` int NOT NULL,
  `nombre_completo` varchar(120) NOT NULL,
  `correo` varchar(150) NOT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  `estado_cuenta` enum('pendiente','activa','bloqueada') NOT NULL DEFAULT 'pendiente',
  `fecha_creacion` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_usuario`),
  UNIQUE KEY `correo` (`correo`),
  KEY `fk_usuarios_rol` (`id_rol`),
  CONSTRAINT `fk_usuarios_rol` FOREIGN KEY (`id_rol`) REFERENCES `roles` (`id_rol`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuarios`
--

LOCK TABLES `usuarios` WRITE;
/*!40000 ALTER TABLE `usuarios` DISABLE KEYS */;
INSERT INTO `usuarios` VALUES (1,1,'Cliente Prueba','cliente.prueba@example.com','6180000000','123456789qwe','activa','2026-10-21 09:10:46'),(2,5,'Jason','jasonprueba1@gmail.com','6750000000','scrypt:32768:8:1$6yFThIxOgIKiFpUd$e8013758fb378f68015bc9237d6d4e0fa984f18762ccad2213a4bca83080007a0b2fb6115e8d631242e0c0c332fdcc70705d3911646fbe7311c7842775862da1','activa','2026-10-21 09:58:33'),(3,1,'Cliente de Prueba','cliente.prueba@enviomx.com','6181234567','scrypt:32768:8:1$3SDqpEmdbggwvcYR$4687c1f5142dbc673fc911ee5a41e96db970639c0a159f2dc46b4c1f5bf1f07e9809d2a153b38cc7663c7ca5e31f6a43d20f647d6aa50c679a528ad0e64e49ad','activa','2026-11-07 00:51:12'),(4,2,'Vendedor de Prueba','vendedor.prueba@enviomx.com','6187654321','scrypt:32768:8:1$xik2NnRj2jcboPjf$123451b6fcd6a0842e213e90c2d24a8b09953573c718a337accf3a622db02044442268a998268df53087639db40c0f118037ec3c0dddc412a7a411f4604d4b34','activa','2026-11-07 00:51:12'),(6,1,'Cliente de Prueba Jason','jasonprueba1enviomx@gmail.com','6751011010','scrypt:32768:8:1$lA6F04gp0lgKA2my$4bd127937926203dd53f63dff30ff28a9d232d5b6ad7662320177177097d616bdfa610309ac266e1d06b1c8be9cade87ccad1f48df8d642004d759a966df52b9','activa','2026-11-30 07:11:59'),(7,2,'Vendedor de Prueba Jason','jasonpruebavendedor1enviomx@gmail.com','6181010101','scrypt:32768:8:1$gUR52MMuVevqPaCH$516055cd2cc7afc58606bf7abb9b497490322b0cd48824fa8a147f25d9493d69a4369247b856c49cca28f693fd0bd0c6c0de76ddad479153be01acaa638d7096','activa','2026-11-30 07:11:59'),(8,1,'Marisol R','newsites69@gmail.com','6180000000','scrypt:32768:8:1$GD6Fi1zIWbA0tu9P$231b246b3ab5a8b6e8bd73d252e61fc42102aa6df53f1eb0baa4675b01ce2e4a9b5bd33c71fd14e1749be216e9caef1dc6aa31a4a00555e11936ccc88fbfb9bf','activa','2026-11-30 10:26:39');
/*!40000 ALTER TABLE `usuarios` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-01 13:08:22
