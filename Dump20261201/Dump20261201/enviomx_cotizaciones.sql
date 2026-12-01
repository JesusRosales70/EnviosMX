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
-- Table structure for table `cotizaciones`
--

DROP TABLE IF EXISTS `cotizaciones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cotizaciones` (
  `id_cotizacion` int NOT NULL AUTO_INCREMENT,
  `folio` varchar(30) NOT NULL,
  `id_cliente` int NOT NULL,
  `id_servicio` int NOT NULL,
  `origen_direccion` varchar(200) NOT NULL,
  `origen_ciudad` varchar(100) NOT NULL,
  `origen_estado` varchar(100) NOT NULL,
  `origen_cp` varchar(10) NOT NULL,
  `destino_direccion` varchar(200) NOT NULL,
  `destino_ciudad` varchar(100) NOT NULL,
  `destino_estado` varchar(100) NOT NULL,
  `destino_cp` varchar(10) NOT NULL,
  `peso_kg` decimal(8,2) NOT NULL,
  `largo_cm` decimal(8,2) DEFAULT NULL,
  `ancho_cm` decimal(8,2) DEFAULT NULL,
  `alto_cm` decimal(8,2) DEFAULT NULL,
  `importe_estimado` decimal(10,2) NOT NULL DEFAULT '0.00',
  `estado` enum('solicitada','enviada','aceptada','rechazada','vencida') NOT NULL DEFAULT 'solicitada',
  `notas` varchar(500) DEFAULT NULL,
  `fecha_creacion` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `id_vendedor` int DEFAULT NULL,
  PRIMARY KEY (`id_cotizacion`),
  UNIQUE KEY `folio` (`folio`),
  KEY `fk_cotizaciones_cliente` (`id_cliente`),
  KEY `fk_cotizaciones_servicio` (`id_servicio`),
  KEY `fk_cotizaciones_vendedor` (`id_vendedor`),
  CONSTRAINT `fk_cotizaciones_cliente` FOREIGN KEY (`id_cliente`) REFERENCES `clientes` (`id_cliente`),
  CONSTRAINT `fk_cotizaciones_servicio` FOREIGN KEY (`id_servicio`) REFERENCES `servicios` (`id_servicio`),
  CONSTRAINT `fk_cotizaciones_vendedor` FOREIGN KEY (`id_vendedor`) REFERENCES `usuarios` (`id_usuario`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cotizaciones`
--

LOCK TABLES `cotizaciones` WRITE;
/*!40000 ALTER TABLE `cotizaciones` DISABLE KEYS */;
INSERT INTO `cotizaciones` VALUES (1,'COT-95AD4B7BCF',1,1,'Calle de prueba 123, Centro','Durango','Durango','34000','Avenida de prueba 456, Centro','Ciudad de México','Ciudad de México','06000',2.00,20.00,15.00,10.00,175.00,'solicitada',NULL,'2026-10-21 09:10:46',4),(2,'COT-EFE4D3F9BF',2,1,'Calle de prueba 123, Centro','Durango','Durango','34000','Avenida de prueba 456, Centro','Ciudad de México','Ciudad de México','06000',3.00,50.00,30.00,30.00,175.00,'solicitada',NULL,'2026-11-30 07:15:55',NULL),(3,'COT-2EE2505B8D',2,3,'Calle de prueba 123, Centro','Durango','Durango','34000','Avenida de prueba 456, Centro','Ciudad de México','Ciudad de México','06000',5.00,30.00,30.00,30.00,400.00,'solicitada',NULL,'2026-11-30 07:19:04',NULL),(4,'COT-D31DEDB51F',3,2,'Calle de prueba 123, Centro','Durango','Durango','34000','Avenida de prueba 456, Centro','Ciudad de México','Ciudad de México','06000',70.00,50.00,30.00,100.00,250.00,'solicitada',NULL,'2026-11-30 10:26:39',NULL);
/*!40000 ALTER TABLE `cotizaciones` ENABLE KEYS */;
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
