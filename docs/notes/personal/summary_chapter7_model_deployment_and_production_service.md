# Chapter 7: Model Deployment and Prediction Service
*Comprehensive Summary from "Designing Machine Learning Systems" by Chip Huyen*

## Overview

This chapter focuses on deploying ML models to production environments, emphasizing that "production is a spectrum" - ranging from generating plots in notebooks for business teams to keeping models running for millions of users daily with millisecond latency and 99% uptime.

## Key Deployment Challenges

The hard parts of deploying a model to production include: making your model available to a large number of users with millisecond latency and 99% uptime, realizing when a model is failing in production and automatically notifying the right person, and seamlessly deploying updates to fix production bugs.

## ML Deployment Myths

The chapter addresses four common deployment myths:
- **Myth 1**: You only deploy one or two ML models at a time
- **Myth 2**: If we don't do anything, model performance remains the same
- **Myth 3**: You won't need to update your models as much
- **Myth 4**: Most ML engineers don't need to worry about scale

## Batch vs Online Prediction

### Batch Prediction
- Predictions generated periodically (hourly, daily, weekly)
- Results stored and retrieved when needed
- **Perfect for your DAF project's monthly maintenance workflow**
- Lower computational cost per prediction
- Suitable for scenarios where predictions don't need to be immediate

### Online Prediction
- Predictions generated in real-time as requests come in
- Lower latency but higher computational cost
- Required when predictions need to be immediate
- More complex infrastructure requirements

### **Key for Your Project**: From Batch to Online Migration
The chapter covers strategies for transitioning "From Batch Prediction to Online Prediction", which could be valuable if TB wants to evolve from monthly to real-time predictions later.

## Unifying Batch and Streaming Pipelines

A critical concept: "To avoid bugs that may result from different implementations of the same logic, one should implement a unified data pipeline that is shared across stream processing and batch processing".

**Relevance to Your Project**: Essential for integrating your heterogeneous data sources (SQL, PDF, Excel, RDW, rFMS) into a single cohesive system.

## Model Compression

Four main techniques for reducing model size and improving deployment efficiency:

### 1. Low-Rank Factorization
**Intuition**: Replace high-dimensional tensors with lower dimension ones. **Example**: Compact convolutional filters for CNNs. **Cons**: Methods tend to be specific for certain types of models and require deep understanding of underlying architectures.

### 2. Knowledge Distillation
**Technique**: Train a simpler student model to behave like a complex teacher model. **Example**: DistilBERT reduces BERT model size by 40% while retaining 97% of language understanding capabilities and being 60% faster. **Pros**: Works regardless of architectural differences between teacher and student.

### 3. Pruning
**Method**: Identify which nodes in a neural network contribute little to prediction and either eliminate them or set weights to zero. **Warning**: Pruning can introduce biases to your model.

### 4. Quantization
**Approach**: Use fewer bits to store the weights of a neural network instead of 32-bit precision floats. **Benefits**: Smaller memory footprint, ability to train bigger models, increased batch size for faster training, and reduced computation for faster inference.

## ML on Cloud and Edge

The chapter covers "ML on the Cloud and on the Edge" including "Compiling and Optimizing Models for Edge Devices" and "ML in Browsers" - relevant for deploying models to TB's various locations and potentially mobile/tablet interfaces for mechanics.

## Production Deployment Considerations

### Team Structure
The chapter discusses whether "the engineers that create the model are the same that deploy it and operate it" versus having separate teams, with Chip believing "the first arrangement (you built it, you deploy it) is better".

### Model Serving Infrastructure
- Model stores for versioning and management
- Monitoring and alerting systems
- Automated deployment pipelines
- Rollback capabilities for failed deployments

## Relevance to Your DAF Predictive Maintenance Project

### Direct Applications:
1. **Monthly Batch Processing**: Perfect match for your automated monthly workflow
2. **Multi-Source Data Integration**: Unified pipeline concepts for SQL/PDF/Excel/RDW/rFMS data
3. **Model Compression**: Important for deploying to TB's distributed locations
4. **Production Monitoring**: Critical for tracking model performance over time

### CRISP-DM Integration:
- **Deployment Phase**: Direct application of chapter concepts
- **Evaluation Phase**: Production monitoring strategies
- **Business Understanding**: Aligning deployment approach with TB's operational constraints

### Azure DevOps Alignment:
- Sprint 7-8 (Tool Refinement): Model compression and optimization
- Sprint 9 (Finalization): Production deployment and monitoring setup

## Key Takeaways for Your Project:

1. **Start with Batch**: Your monthly workflow aligns perfectly with batch prediction patterns
2. **Plan for Scale**: Consider how the system might evolve to handle more frequent predictions
3. **Unified Pipeline**: Critical for handling your diverse data sources consistently
4. **Monitor Everything**: Set up comprehensive monitoring from day one
5. **Compression Matters**: Important for deploying across TB's multiple locations efficiently